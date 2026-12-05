# LLM Tutor Rank · 论文共同署名榜

仅展示已核对的共同署名，不推断实际指导、雇佣或实习。默认快照来自上传的 2026-12-05 数据，复算核对 46 位教师、354 对去重组合和 56 篇计分论文。发布包不包含原 ZIP、学生身份表、内部审核备注或原始名录。页面提供教师搜索、厂商筛选、排序、独立论文依据和覆盖统计。

## 打开与发布

- 本地：直接打开 `index.html`，不需要依赖或构建工具。
- GitHub Pages：将此压缩包的**内容**提交到目标仓库根目录的 `main` 分支（保留隐藏的 `.github/` 文件夹）。在 GitHub 仓库的 **Settings → Pages → Build and deployment → Source** 选 **GitHub Actions**。如第一次提交发生在启用 Pages 之前，在 **Actions → Publish LLM Tutor Rank → Run workflow** 对 `main` 手动运行一次。
- 成功运行时，Actions 的 deployment 显示准确站点地址。GitHub Pages 通常对互联网公开；不要把原始榜单 ZIP 或内部审核文件提交到仓库。只把这个发布包提交到你批准公开的仓库。
- [GitHub Pages 配置说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## 每两小时更新

`17 */2 * * *` 每两小时检查一次 Hugging Face Daily Papers 近七天条目（每天至多 100 条），从标题筛出主题线索，排除当前快照已经发现的 arXiv ID。网站把候选论文和最后成功检查时间单独展示，从不自动把同名作者或待核论文计入榜单。计划可能因 GitHub 队列延迟；公共仓库长期没有活动时 GitHub 可能停用 schedule。来源失败时定时部署失败，已上线版本不受影响。无需给脚本注入 GitHub 或 Hugging Face 个人密钥。

公开榜单的分数只由已核复的快照更新。新版原始 ZIP 必须含同步生成的 `snapshot/counts.json`。将 ZIP 保留在仓库外，再执行：

```sh
python3 export.py /path/to/LLM-Tutor-Rank-source.zip
python3 check.py
```

提交 `rank-data.js` 和 `known-ids.json` 即可更新已核实榜单。自动发现只是原始采集流程的轻量补充，不保证覆盖所有厂商。
