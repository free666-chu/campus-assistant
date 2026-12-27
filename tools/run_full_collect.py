"""端到端完整采集：跑一遍 xuexitong.fetch_all，验证新重写逻辑。"""
import json
import sys

import _paths  # noqa: E402
sys.path.insert(0, str(_paths.XUEXITONG_HOME))

from xuexitong import fetch_all  # noqa: E402


def main() -> None:
    data = fetch_all(cache=False)
    cs = data.get("courses_summary") or {}
    ts = data.get("tasks_summary") or {}
    skipped = data.get("skipped_courses") or []
    tasks = data.get("tasks") or {}
    unexpired = tasks.get("unexpired") or []
    print("=" * 60)
    print("课程:", cs.get("total"), " 未完成:", cs.get("unfinished"))
    print("任务: 未过期", ts.get("unexpired"), " 已过期", ts.get("expired"), " 无截止", ts.get("unknown"))
    print("跳过课程数:", len(skipped))
    for s in skipped[:5]:
        print("  跳过:", s)
    print("未过期任务(前10):")
    for t in unexpired[:10]:
        print("  ", t.get("course"), "-", t.get("title"), "|", t.get("type"), "|", t.get("remaining_text"))
    # 保存结果供查看
    with open(str(_paths.CAMPUS_ROOT / "tools" / "full_collect_result.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("结果已写入 tools/full_collect_result.json")


if __name__ == "__main__":
    main()
