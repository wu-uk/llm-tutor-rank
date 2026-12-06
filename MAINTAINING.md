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


## 按高校找遗漏论文

[CSRankings](https://csrankings.org/) 仅作浏览入口，不作为排名或公开数据源：

1. 选院校和研究方向，打开教师的 DBLP 个人页。用学校官网确认教职，按 DBLP 人物 ID 排除同名。
2. 从该教师的论文列表找厂商或模型相关论文。未被 DBLP 收录的近期论文，可从学校实验室、官方模型仓库或 arXiv 继续查。
3. 对照原始论文的具体版本与正式作者、厂商和发表日期。同期学生身份另用公开资料核对；按 arXiv ID / DOI 去掉同篇的多个版本，同一教师与同一学生跨篇只计一次。只有通过核验的聚合结果才能发布。

例如，上海交通大学[陈谐的 DBLP 页面](https://dblp.org/pid/86/11429-1.html)可找到 [AuK](https://arxiv.org/abs/2609.08936v1)。每两小时的维护会轮查该渠道，不复制或分发 CSRankings 的名录或排名。

品牌图标仅用来辨认机构。MiMo 使用[小米官网图标](https://i02.appmifile.com/i18n/scm/favicon.png)；按[国科大章程第二条](https://hudong.moe.gov.cn/srcsite/A02/zfs_gdxxzc/201605/t20160518_245198.html)，国科大采用中国科学院院徽，榜单仅显示[徽章的圆形部分](https://commons.wikimedia.org/wiki/File:Seal_of_the_Chinese_Academy_of_Sciences.png)。

校徽新增或换源时，先核对学校官网的图形和版本，再检查实际大小下的效果。浅色底只用原色或深色版本；横版图优先显示校徽，不把缩得过小的文字锁定版当图标。图片不可用或无法确认时显示学校简称，不用反白版凑数。
