# FreeCAD 入门与参数化建模

这是一本从 [FreeCAD-Documentation-Project](https://github.com/Reqrefusion/FreeCAD-Documentation-Project) 的英文原文改写、翻译而来的中文 Markdown 书，使用 mdBook 构建。

## 构建

环境：mdBook 0.5.4 或兼容版本。

```powershell
cd freecad-mdbook
mdbook build
mdbook serve --open
```

构建结果在 `book/`，入口是 `book/index.html`。`mdbook serve` 用于本地预览；不启动服务也能直接打开静态页面。

可选的静态检查：

```powershell
python tools/检查.py
```

它会检查目录引用的正文、章节内的相对链接和图片、代码围栏以及残留的 wiki 标记。

## 目录

```text
freecad-mdbook/
├─ book.toml                  构建与页面配置
├─ README.md
├─ book/                      已编译静态站点（mdbook build 的产物）
├─ sources/english/           选入章节的英文原文快照
├─ tools/检查.py              目录、链接、图片与 wiki 标记检查
├─ theme/custom.css           中文排版样式
└─ src/
   ├─ SUMMARY.md              阅读目录
   ├─ 00-关于本书.md
   ├─ 01-…08-…                八章正文
   ├─ 附录/                   工作台、术语、来源与许可
   └─ images/                 来自上游的截图
```

## 范围

首卷八章覆盖：认识 FreeCAD、安装与初次配置、界面与工作台、三维视图与选择、文档与参数化、2×4 积木建模实例，以及两章 Python 脚本练习。它不是上游仓库全部七千多个英文页面的全量翻译；选页和改写边界见[关于本书](src/00-关于本书.md)。

源快照固定在上游提交 `943890abf5c6a0eb740a284904ecce749261999f`（2026-11-27）。选入页面的英文原文保存在 `sources/english/`；逐页来源链接、图片清单和许可说明见 `src/附录/来源与许可.md`。

## 许可

原文和图片的版权归 FreeCAD 文档社区及相应作者所有。上游 `License` 页面把文档标为 CC BY 3.0，`Manual:Introduction` 页面则标明手册使用 CC BY 4.0；本译本按上述署名要求保留来源。中文改写和新增结构按 CC BY-SA 4.0 发布。再分发时请同时保留来源链接、作者署名和许可说明。
