# 世界之外 · Worlds

## 改稿

在 GitHub 上打开 `manuscript/` 中对应章节的 UTF-8 文本，点击铅笔图标编辑。第一行是章节标题，段落之间留空行。提交到分支并通过 Pull Request 合并到 `main`，可以先检查差异，再更新阅读站。小修也可直接提交到 `main`。GitHub Actions 会从正文生成网页并发布。

英文稿放在 `manuscript/en/`，每章与中文版使用同名文件。英文标题首行示例为 `# Chapter One: Two Molotov Cocktails`。发布后，目录和各章页首都可切换语言。

## 本地预览

在本目录运行 `python3 build.py`，再运行 `python3 -m http.server 8000`。浏览器打开 [http://localhost:8000](http://localhost:8000)。

## 配置发布

将本站源文件提交到 GitHub 仓库的 `main` 分支。在 **Settings → Pages** 下将 **Source** 设为 **GitHub Actions**。必要时从 **Actions → Publish Worlds → Run workflow** 触发首次发布。Pages 设置显示读者访问地址。
