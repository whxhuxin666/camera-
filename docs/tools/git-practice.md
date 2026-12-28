# 2026-12-28｜用摄像头功能练习 Git

练习文件是 camera.txt。录像、人形识别和区域入侵是用来模拟开发的文字记录，不代表这些功能已在板端实现。

## 从修改到上传

| 命令 | 发生了什么 |
|---|---|
| `git init` | 在当前目录初始化本地仓库 |
| `git status` | 查看当前分支、未跟踪文件、未暂存和已暂存的修改 |
| `git add camera.txt` | 把文件此刻的内容放进暂存区，之后继续编辑要重新 add |
| `git commit -m "更新摄像头预览到 v3"` | 将暂存区的快照保存为本地提交，-m 后面是提交说明 |
| `git push` | 将本地分支的提交推送到远程 |

工作区是平时编辑的文件。暂存区通常由 .git/index 记录。本地仓库保存历史版本，不会给每次提交额外生成一份可见的文件。可以多次 add 后一次 commit。

## 如何知道改了什么

```bash
git diff                       # 工作区与暂存区
git diff --staged              # 暂存区与当前提交
git log --oneline --all --graph --decorate
git diff HEAD~1 HEAD           # 当前提交与它的第一父提交之间的变化
git show HEAD~1:camera.txt     # 只查看旧内容
```

练习时追加 v2 后能看到新增行。执行 add 后，工作区和暂存区一致，git diff 就没有输出了。此时用 git diff --staged 仍能看到准备提交的内容。

## 分支与冲突

创建 dev 时，它和 master 指向同一次提交。切换分支后，新提交只推动当前分支。HEAD 通常指向当前分支。

```bash
git branch dev
git switch dev
# 在 dev 上编辑、暂存并提交功能
git switch master
git merge dev
```

第一次合并后，两个分支又在同一位置分别追加了录像和区域入侵。合并时 Git 无法决定如何组合两行。

```text
  <<<<<<< HEAD
  Video recording
  =======
  Region intrusion detection
  >>>>>>> dev
```

这次两个功能都要，保留两行并删除三行冲突标记。保存文件后还要告诉 Git 已处理。

```bash
git add camera.txt
git diff --staged
git commit -m "解决合并冲突，保留录像和区域入侵功能"
git branch -d dev
```

删除已合并的 dev 分支后，原提交仍可从 master 的历史中找到。

## 恢复文件与撤销提交

| 命令 | 用途 |
|---|---|
| `git restore camera.txt` | 用暂存区覆盖工作区文件，会丢弃该文件未暂存的改动 |
| `git restore --source=HEAD~1 camera.txt` | 用旧版本覆盖工作区文件，分支位置不变 |
| `git restore --staged camera.txt` | 将暂存区的文件恢复为 HEAD 版本，保留工作区修改 |
| `git revert <提交ID>` | 新建一次提交抵消指定改动，保留原历史 |
| `git reset --soft HEAD~1` | 将当前分支移到第一父提交，保留暂存区和工作区，适合整理未推送的提交 |

撤销区域入侵功能时再次遇到冲突。这次只保留录像，编辑后执行 git add camera.txt，再执行 git revert --continue。若打开 Vim，按 Esc，输入 :wq 并回车即可保存退出。要取消本次撤销可执行 git revert --abort。

## GitHub 远程同步

已有本地项目，首次连接空远程仓库时用下面的命令。练习仓库使用 master，其他项目要换成实际分支名。

```bash
git remote add origin <仓库地址>
git remote -v
git push -u origin master
```

origin 是远程仓库别名，-u 建立分支跟踪关系。另一台电脑可以用 git clone <仓库地址> 下载仓库。

- git fetch origin 获取远程更新，可先用 git log --oneline HEAD..origin/master 查看远程新增的提交。
- git pull --no-rebase 获取远程更新，再用 merge 整合到当前分支。可以快进时直接快进。
- 如果推送因远程分支领先而被拒绝，先检查 git status，再拉取。发生合并冲突时，编辑文件、git add、git commit，最后重新 git push。
