from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .clients import HTTPClient
from .config import AIConfig


@dataclass
class ChatSession:
    system_prompt: str
    messages: list[dict[str, str]] = field(default_factory=list)

    def to_payload_messages(self) -> list[dict[str, str]]:
        return [{"role": "system", "content": self.system_prompt}, *self.messages]


class OpenAICompatibleAnalyzer:
    def __init__(self, config: AIConfig | None = None):
        self.config = config or AIConfig()
        self.http = HTTPClient(timeout=self.config.timeout)

    def _chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        if not self.config.api_key:
            raise ValueError("OPENAI_API_KEY 未设置，无法进行AI分析")

        result = self.http.post_json(
            f"{self.config.base_url.rstrip('/')}/chat/completions",
            {
                "model": self.config.model,
                "messages": messages,
                "temperature": temperature,
            },
            headers={"Authorization": f"Bearer {self.config.api_key}"},
        )
        return result["choices"][0]["message"]["content"]

    def analyze_snapshot(self, snapshot: dict[str, Any], question: str = "请总结市场风险和机会") -> str:
        return self._chat(
            [
                {
                    "role": "system",
                    "content": "你是资深量化研究员，基于给定JSON做严谨分析，输出重点、风险和行动建议。",
                },
                {
                    "role": "user",
                    "content": f"问题：{question}\n\n数据快照JSON：\n{json.dumps(snapshot, ensure_ascii=False)[:120000]}",
                },
            ]
        )

    def new_chat_session(self, snapshot: dict[str, Any], opening_question: str) -> tuple[ChatSession, str]:
        session = ChatSession(
            system_prompt=(
                "你是股票研究助手，必须基于给定快照进行回答。"
                f"以下是市场快照：\n{json.dumps(snapshot, ensure_ascii=False)[:90000]}"
            )
        )
        answer = self.ask(session, opening_question)
        return session, answer

    def ask(self, session: ChatSession, user_input: str) -> str:
        session.messages.append({"role": "user", "content": user_input})
        answer = self._chat(session.to_payload_messages(), temperature=0.3)
        session.messages.append({"role": "assistant", "content": answer})
        return answer

    @staticmethod
    def save_session(session: ChatSession, output: str | Path) -> Path:
        out = Path(output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps({"system_prompt": session.system_prompt, "messages": session.messages}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return out

    @staticmethod
    def load_session(path: str | Path) -> ChatSession:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return ChatSession(system_prompt=raw["system_prompt"], messages=raw.get("messages", []))
