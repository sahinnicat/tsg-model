import json
import logging
import re
from typing import Any, Dict, List
from openai import AzureOpenAI

from ..modules.config_loader import ConfigLoader
from .prompts import consumer_system_prompt, dealer_system_prompt


class GPTCommenter:
    def __init__(self, doc_type: str = "Tüketici"):
        self.config = ConfigLoader.load_config()
        self.client = AzureOpenAI(
            api_key=self.config["openai"]["AZURE_OPENAI_API_KEY"],
            azure_endpoint=self.config["openai"]["AZURE_OPENAI_ENDPOINT"],
            api_version=self.config["openai"]["AZURE_OPENAI_API_VERSION"],
            max_retries=self.config["openai"]["AZURE_OPENAI_RETRIES"],
        )
        self.model_name = self.config["openai"]["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"]
        self.doc_type = doc_type
        self.logger = logging.getLogger("api_logger")

    # -------------------------
    # Robust normalization utils
    # -------------------------
    @staticmethod
    def _strip_code_fences(s: str) -> str:
        if not isinstance(s, str):
            return s
        m = re.search(r"```(?:json)?\s*(.*?)\s*```", s, re.DOTALL | re.IGNORECASE)
        return m.group(1) if m else s

    @staticmethod
    def _extract_json_substring(s: str) -> str:
        """
        Extract the first plausible JSON array/object substring (prefers array).
        """
        if not isinstance(s, str):
            return s

        def _extract(first_char: str, last_char: str) -> str:
            stack = 0
            start_idx = None
            for i, ch in enumerate(s):
                if ch == first_char and stack == 0:
                    start_idx = i
                    stack = 1
                    break
            if start_idx is None:
                return ""
            for j in range(start_idx, len(s)):
                if s[j] == first_char:
                    stack += 1
                elif s[j] == last_char:
                    stack -= 1
                    if stack == 0:
                        return s[start_idx:j+1]
            return ""

        arr = _extract("[", "]")
        if arr:
            return arr
        obj = _extract("{", "}")
        if obj:
            return obj
        return s

    @staticmethod
    def _loads_maybe_double(s: str) -> Any:
        """
        json.loads; if result is a JSON-looking string, try loading again.
        """
        obj = json.loads(s)
        if isinstance(obj, str):
            ss = obj.strip()
            if ss and ss[0] in "[{":
                try:
                    return json.loads(ss)
                except Exception:
                    return obj
        return obj

    @classmethod
    def _normalize_comment_payload(cls, raw: Any) -> List[Dict[str, Any]]:
        """
        Normalize model output into:
            List[ { "konu": str, "özet": any } ]
        Accepts list/dict/str (incl. code fences, JSON-in-string, double-encoded).
        """
        if isinstance(raw, list):
            out: List[Dict[str, Any]] = []
            for it in raw:
                out.extend(cls._normalize_comment_payload(it))
            return out

        if isinstance(raw, dict):
            konu = next((raw.get(k) for k in ("konu", "Konu")), None)
            ozet = next((raw.get(k) for k in ("özet", "ozet", "Özet", "Ozet")), None)
            # If özet is a JSON string, decode it
            if isinstance(ozet, str):
                ss = ozet.strip()
                if ss and ss[0] in "{[":
                    try:
                        ozet = cls._loads_maybe_double(
                            cls._extract_json_substring(cls._strip_code_fences(ss))
                        )
                    except Exception:
                        pass
            if konu is not None:
                return [{"konu": str(konu).strip(), "özet": ozet}]
            return []

        if isinstance(raw, str):
            s = raw.strip()
            if not s:
                return []

            # 1) remove code fences
            s = cls._strip_code_fences(s)

            # 2) try to load JSON (handles arrays/objects and double-encoded)
            if s and s[0] in "[{":
                try:
                    obj = cls._loads_maybe_double(cls._extract_json_substring(s))
                    return cls._normalize_comment_payload(obj)
                except Exception:
                    pass

            # 3) heuristic fallback: "<topic>: <text>"
            m = re.match(r"^\s*([^:—\-]+)\s*[:—\-]\s*(.*)$", s)
            if m:
                return [{"konu": m.group(1).strip(), "özet": (m.group(2).strip() or None)}]
            return []

        # Unknown type → empty
        return []

    # -------------------------
    # Public API
    # -------------------------
    def generate_comment(self, key: str, text: str, date: str) -> Dict[str, Any]:
        if self.doc_type == "Tüketici":
            prompt = consumer_system_prompt
        elif self.doc_type == "Satıcı":
            prompt = dealer_system_prompt
        else:
            raise ValueError("Invalid document type. Choose 'Tüketici' or 'Satıcı'.")

        try:
            completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": text}
                ],
                temperature=0.3,  # Lower temperature for more deterministic output
            )
        except Exception as e:
            self.logger.error(f"OpenAI call failed for '{key}': {e}")
            return {"date": date, "comment": []}

        raw = completion.choices[0].message.content

        # Normalize into list[{"konu": "...", "özet": ...}]
        try:
            comments = type(self)._normalize_comment_payload(raw)
            if not isinstance(comments, list):
                self.logger.warning(f"[{key}] Normalizer did not return list; coercing to empty.")
                comments = []
        except Exception as e:
            self.logger.error(f"[{key}] Normalization error: {e}")
            self.logger.info(f"Received output for {key}: {raw}")
            comments = []

        # Enforce final contract: list of dicts with required keys
        clean: List[Dict[str, Any]] = []
        for c in comments:
            if isinstance(c, dict) and ("konu" in c):
                konu = str(c.get("konu", "")).strip()
                ozet = c.get("özet") if "özet" in c else c.get("ozet")
                clean.append({"konu": konu, "özet": ozet})

        return {"date": date, "comment": clean}

    def process_blocks(self, blocks: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        output: Dict[str, List[Dict[str, Any]]] = {}
        for name, entries in (blocks or {}).items():
            comments_per_firm: List[Dict[str, Any]] = []
            for entry in entries:  # each entry contains 'date', 'blocks'
                date = entry.get("date")
                for block in entry.get("blocks", []):
                    result = self.generate_comment(name, block, date)
                    if result is not None:
                        comments_per_firm.append(result)
            output[name] = comments_per_firm
        if not output:
            self.logger.warning("No comments generated. Returning an empty dictionary.")
            return {}
        return output
