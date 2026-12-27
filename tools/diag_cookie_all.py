"""诊断：列出两个模块 profile 里的全部 cookie（只读，不启动浏览器）。"""
import os
import sqlite3

import _paths  # noqa: E402

PROFILES = {
    "dreamspace": str(_paths.DREAMSPACE_HOME / ".profile"),
    "xuexitong": str(_paths.XUEXITONG_HOME / ".profile"),
}


def main() -> None:
    for name, root in PROFILES.items():
        print(f"\n===== {name} =====")
        cands = [
            os.path.join(root, "Default", "Network", "Cookies"),
            os.path.join(root, "Default", "Cookies"),
        ]
        for f in cands:
            if not os.path.exists(f):
                continue
            print("db:", f)
            try:
                con = sqlite3.connect("file:" + f + "?mode=ro", uri=True)
                cur = con.cursor()
                cur.execute(
                    "SELECT host_key, name, length(encrypted_value) AS vlen, expires_utc "
                    "FROM cookies ORDER BY host_key, name"
                )
                rows = cur.fetchall()
                con.close()
                if not rows:
                    print("  (空)")
                for r in rows:
                    print("  ", r)
            except Exception as e:  # noqa: BLE001
                print("   读取失败:", repr(e))
            break


if __name__ == "__main__":
    main()
