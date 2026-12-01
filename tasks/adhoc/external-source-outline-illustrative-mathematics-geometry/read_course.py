"""Read IM v.360 Geometry's units, lessons and addressed standards into a JSON worklog.

Fetches the course page https://accessim.org/9-12-aga/geometry?a=teacher, takes the course
outline from the data embedded in it, then fetches each lesson page (one second apart) and
keeps the Common Core codes in the lesson's first "Addressing" list. Writes
``data/course.json`` beside this script: titles, numbers, URLs and codes only, never the
course's own text. Run from anywhere:
``python3 tasks/adhoc/external-source-outline-illustrative-mathematics-geometry/read_course.py``.
"""

import json
import pathlib
import re
import time
import urllib.request

SITE: str = "https://accessim.org"
COURSE: str = SITE + "/9-12-aga/geometry?a=teacher"
OUT: pathlib.Path = pathlib.Path(__file__).resolve().parent / "data" / "course.json"
CODE: re.Pattern[str] = re.compile(r'"title":"(HS[A-Z]-[A-Z]+\.[A-Z]\.\d+[a-z]?)"')


def fetch(url: str) -> str:
    """The page at ``url``, with the embedded JSON's escaped quotes undone."""
    request: urllib.request.Request = urllib.request.Request(
        url, headers={"User-Agent": "outline-reader/1.0"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        body: str = response.read().decode("utf-8")
    return body.replace('\\"', '"').replace("\\\\", "\\")


def addressed(page: str) -> list[str]:
    """The codes between the first "Addressing" heading and the next "Building Toward"."""
    start: int = page.find('Addressing"')
    if start < 0:
        return []
    end: int = page.find("Building Toward", start)
    return sorted(set(CODE.findall(page[start : end if end > 0 else start + 20000])))


def main() -> None:
    """Fetch the outline and every lesson's addressed standards; write the worklog."""
    page: str = fetch(COURSE)
    start: int = page.find('{"id":485928,"title":"Geometry"')
    course: dict[str, object]
    course, _ = json.JSONDecoder().raw_decode(page[start:])
    units: list[dict[str, object]] = []
    unit: dict[str, object]
    for unit in course["units"]:  # type: ignore[union-attr]
        lessons: list[dict[str, object]] = []
        section: dict[str, object]
        for section in unit["sections"]:  # type: ignore[index]
            lesson: dict[str, object]
            for lesson in section["lessons"]:  # type: ignore[index]
                url: str = SITE + str(lesson["path"])
                time.sleep(1)
                lessons.append(
                    {
                        "number": str(lesson["ordinal_title"]).removeprefix("Lesson "),
                        "title": lesson["title"],
                        "section": f"{section['ordinal_title']}: {section['title']}",
                        "url": url,
                        "standards": addressed(fetch(url + "?a=teacher")),
                    }
                )
        units.append(
            {
                "number": str(unit["ordinal_title"]).removeprefix("Unit "),
                "title": str(unit["title"]).strip(),
                "url": SITE + str(unit["path"]),
                "lessons": lessons,
            }
        )
    OUT.write_text(json.dumps(units, indent=1, ensure_ascii=False) + "\n")
    print(f"{sum(len(u['lessons']) for u in units)} lessons in {len(units)} units -> {OUT}")


if __name__ == "__main__":
    main()
