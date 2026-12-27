"""诊断：检查两个模块的登录 cookie 是否存在。只读，不启动浏览器。"""
import os
import sqlite3

import _paths  # noqa: E402

PROFILES = {
    "dreamspace": str(_paths.DREAMSPACE_HOME / ".profile"),
    "xuexitong": str(_paths.XUEXITONG_HOME / ".profile"),
}

WANT = {"dreamspace": "dmkj_web_token", "xuexitong": "_uid"}


def main() -> None:
    for name, root in PROFILES.items():
        print(f"===== {name} =====")
        cands = [
            os.path.join(root, "Default", "Network", "Cookies"),
            os.path.join(root, "Default", "Cookies"),
        ]
        found = False
        for f in cands:
            if os.path.exists(f):
                print("cookie db:", f, os.path.getsize(f), "bytes")
                try:
                    con = sqlite3.connect("file:" + f + "?mode=ro", uri=True)
                    cur = con.cursor()
                    cur.execute(
                        "SELECT host_key, name, length(encrypted_value) AS vlen, expires_utc "
                        "FROM cookies WHERE name=? ORDER BY host_key",
                        (WANT[name],),
                    )
                    rows = cur.fetchall()
                    con.close()
                    if rows:
                        for r in rows:
                            print("  命中:", r)
                    else:
                        print(f"  未找到目标 cookie「{WANT[name]}」")
                    found = True
                except Exception as e:  # noqa: BLE001
                    print("   读取失败:", repr(e))
                break
        if not found:
            print("  未找到 Cookies 数据库")


if __name__ == "__main__":
    main()
