# 마크다운을 html로 바꾼다.
# 문서 곳곳의 마크다운을 H(md)로 자리표시해 두었다가 finalize()에서 pandoc을 한 번만 실행해 한꺼번에 바꾼다.
# pandoc을 문단마다 실행하면 수백 번 실행해야 하므로 느리다.
import re, subprocess


def keep_lines(md):
    """ㄱ. ㄴ. 같은 보기 줄이 한 문단으로 합쳐지지 않게 줄 끝에 강제 줄바꿈을 넣는다."""
    L, code = md.split("\n"), False
    for i in range(len(L) - 1):
        if L[i].startswith("```"): code = not code
        if not code and L[i].strip() and re.match(r"[ㄱ-ㅎ]\.", L[i + 1]):
            L[i] += "  "
    return "\n".join(L)


class Html:
    """H = Html(); x = H("**굵게**"); ...; data = H.finalize(data)"""

    SEP = '<div class="__sep"></div>'

    def __init__(self):
        self.jobs = []

    def __call__(self, md):
        self.jobs.append(keep_lines(md))
        return {"__h": len(self.jobs) - 1}

    def finalize(self, obj):
        joined = ("\n\n" + self.SEP + "\n\n").join(self.jobs)
        html = subprocess.run(["pandoc", "-f", "gfm", "-t", "html", "--no-highlight", "--wrap=none"],
                              input=joined, capture_output=True, text=True, check=True).stdout
        parts = [p.strip() for p in html.split(self.SEP)]
        assert len(parts) == len(self.jobs), (len(parts), len(self.jobs))

        def fill(o):
            if isinstance(o, dict):
                if "__h" in o:
                    p = parts[o["__h"]]
                    # 한 문단짜리는 <p>를 벗겨 줄 안에 넣기 쉽게 한다
                    if p.startswith("<p>") and p.endswith("</p>") and p.count("<p>") == 1: p = p[3:-4]
                    return p
                return {k: fill(v) for k, v in o.items()}
            if isinstance(o, list): return [fill(v) for v in o]
            return o
        return fill(obj)


def plain_len(md):
    """읽기 시간 계산용 글자 수: 그림, 태그, 마크다운 기호를 뺀다."""
    return len(re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]+>|[#*`|>-]", "", md).strip())


def image_count(md):
    return len(re.findall(r"!\[|<img", md))
