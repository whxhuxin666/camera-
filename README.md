# 泰山派摄像头学习记录

记录 RK3566 摄像头项目中的视频采集、网络发送和 Windows 预览。

| 分类 | 笔记 | 内容 |
|---|---|---|
| 运行机制 | [从内存泄漏到硬中断为什么不能睡眠](docs/runtime/interrupt-and-sleep.md) | malloc 与 calloc、内核分配标志、执行上下文、PCB、current 和摄像头取帧 |
| 运行机制 | [多客户端视频发送](docs/runtime/multi-client-streaming.md) | 主线程、发送线程、队列分发与退出流程 |
| 场景问题排查 | [场景问题排查](docs/troubleshooting/scene-troubleshooting.md) | 黑屏、绿屏、双客户端发送阻塞和网络吞吐量实测 |
| 运行机制 | [从设备发现到视频画框](docs/runtime/client-and-ai.md) | Windows 客户端、TCP 收帧与区域入侵方案 |
| 场景问题排查 | [稳定性与双端抓包](docs/troubleshooting/stability-capture.md) | 资源回收、tcpdump 与 Wireshark 实验 |
| 开发工具 | [Git 实操记录](docs/tools/git-practice.md) | 暂存、版本恢复、分支冲突与 GitHub 同步 |
