from pathlib import Path
import re
from urllib.parse import unquote


书根 = Path(__file__).resolve().parent.parent
源目录 = 书根 / "src"
目录文件 = 源目录 / "SUMMARY.md"


def 列出正文():
    return [目录文件, *sorted(p for p in 源目录.rglob("*.md") if p != 目录文件)]


def 清理目标(目标):
    目标 = unquote(目标.strip())
    目标 = 目标.split("#", 1)[0]
    return 目标


def 检查():
    目录文字 = 目录文件.read_text(encoding="utf-8")
    目录目标 = re.findall(r"\]\(([^)]+\.md)\)", 目录文字)
    错误 = []
    警告 = []
    已引用文件 = set()
    已引用图片 = set()
    正文字数 = 0
    wiki记号 = ["<translate>", "</translate>", "<!--T:", "<languages/>", "{{", "}}", "[[", "]]"]

    for 目标 in 目录目标:
        路径 = (目录文件.parent / unquote(目标)).resolve()
        if not 路径.exists():
            错误.append(f"目录指向不存在的文件：{目标}")
        else:
            已引用文件.add(路径)

    for 文件 in 源目录.rglob("*.md"):
        if 文件 != 目录文件 and 文件.resolve() not in 已引用文件:
            警告.append(f"正文未出现在目录中：{文件.relative_to(书根)}")

    for 文件 in 列出正文():
        文字 = 文件.read_text(encoding="utf-8")
        相对 = 文件.relative_to(书根)
        正文 = 文字 if 文件 == 目录文件 else 文字

        for 记号 in wiki记号:
            if 记号 in 正文:
                错误.append(f"{相对} 仍含 wiki 记号 {记号!r}")

        if 正文.count("```") % 2:
            错误.append(f"{相对} 的代码围栏没有成对")

        for 匹配 in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", 文字):
            目标 = 清理目标(匹配.group(1))
            if not 目标 or "://" in 目标:
                continue
            路径 = (文件.parent / 目标).resolve()
            已引用图片.add(路径)
            if not 路径.exists():
                错误.append(f"{相对} 引用了不存在的图片：{目标}")

        for 匹配 in re.finditer(r"(?<!!)\[[^\]]*\]\(([^)]+)\)", 文字):
            目标 = 清理目标(匹配.group(1))
            if not 目标 or "://" in 目标 or 目标.startswith("mailto:"):
                continue
            路径 = (文件.parent / 目标).resolve()
            if not 路径.exists():
                错误.append(f"{相对} 的相对链接不存在：{目标}")
            elif 路径.suffix == ".md":
                已引用文件.add(路径)

        if 文件 != 目录文件:
            正文字数 += len(re.findall(r"[\u4e00-\u9fff]", 文字))

    全部图片 = {p.resolve() for p in (源目录 / "images").glob("*") if p.is_file()}
    for 图片 in sorted(全部图片 - 已引用图片):
        警告.append(f"图片没有被任何章节引用：{图片.name}")

    print(f"已检查正文文件：{len(已引用文件)}")
    print(f"中文字符数（不含目录和不计空白）：{正文字数}")
    print(f"图片：已引用 {len(已引用图片)} / 共 {len(全部图片)}")
    for 警告项 in 警告:
        print("警告：" + 警告项)
    for 错误项 in 错误:
        print("错误：" + 错误项)
    if not 错误:
        print("检查通过。")
    raise SystemExit(bool(错误))


if __name__ == "__main__":
    检查()
