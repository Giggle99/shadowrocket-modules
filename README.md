# shadowrocket-modules

个人用的 Shadowrocket 模块仓库，带自动同步。

## YouTube 去广告（改进版）

订阅地址（在 Shadowrocket 里添加这个模块链接即可，它会自动更新）：

```
https://raw.githubusercontent.com/Giggle99/shadowrocket-modules/main/youtube-enhanced.module
```

### 它是怎么保持更新的

- 上游原版：[akiralereal/shadowrocket-toolkit](https://github.com/akiralereal/shadowrocket-toolkit) 的 `dist/youtube.module`
- 本仓库的 GitHub Actions 每天跑一次 `patch.py`：拉上游最新版 → 重新打上本地补丁 → 有变化才提交
- 本地补丁（相对上游的两处改动）：
  1. 响应脚本的接口覆盖补上 `log_event` 和 `config`
  2. 嫁接 Maasea 的请求侧脚本两条：`initplayback` 起播干预 + `log_event` 请求处理（字幕翻译关闭）
- 如果哪天上游大改版、补丁锚点对不上，`patch.py` 会直接报错让 Actions 失败，**不会**把坏模块发出去——届时调整 `patch.py` 即可。

### 注意

- 改进版和原版不要同时启用，会对同一批响应重复处理。
- Apple TV 上用不了（tvOS 没有 Shadowrocket），这是 iPhone 侧的方案。
