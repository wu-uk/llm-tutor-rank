# 维护指南

## 本地检查

用浏览器直接打开 `index.html`。修改站点或数据后，在仓库根目录运行：

```sh
python3 check.py
node check-ui.cjs
```

## 更新数据

`rank-data.js` 保存已核实榜单，`known-ids.json` 用于排除快照中已有的论文。更换快照时，在仓库外准备含复算汇总的新版源数据包，再运行：

```sh
python3 export.py /path/to/LLM-Tutor-Rank-source.zip
python3 check.py
```

提交生成的两个公开数据文件。不要把原始压缩包、人物身份表或内部核查材料提交到公开仓库。

## 部署和候选同步

这个仓库的 Pages 来源是 GitHub Actions。[发布工作流](.github/workflows/pages.yml) 在 `main` 推送时部署，每两小时和手动运行时从 Hugging Face Daily Papers 检查近七天的候选，且不写入正式榜单。未核实的记录不会改变排名。

需要手动发布或验证同步时，打开 [Actions → Publish LLM Tutor Rank](https://github.com/wu-uk/llm-tutor-rank/actions/workflows/pages.yml)，选择 **Run workflow → main**，检查 `build`、`deploy` 是否成功，并在 [候选数据文件](https://wu-uk.github.io/llm-tutor-rank/update-data.js)核对 `checkedAt`；榜单首页不会展示待核线索。公开仓库长时间无活动时，GitHub 可能停用计划任务。

候选接口失败时，刷新运行应失败并保留当前线上版本。

