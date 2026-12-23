<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/header-light.svg">
  <img alt="Leo.chen — FDE, AI Agent, Go Backend & Full-Stack Engineer" src="./assets/header-light.svg" width="100%">
</picture>

<h3 align="center">
  📱 联系方式 · 💬 微信 / 手机同号：<code>15852906247</code> · ✉️ <a href="mailto:373471664@qq.com">373471664@qq.com</a>
</h3>

<p align="center">
  <samp>
    <a href="https://github.com/corpdock-ai">@corpdock-ai</a> ·
    <a href="https://github.com/corpdock-ai/corpdock">CorpDock 企坞</a> ·
    <a href="https://github.com/corpdock-ai/dockbridge">DockBridge</a> ·
    Nanjing, China
  </samp>
</p>

### About

Hi, I'm **Leo.chen** — an **FDE (Forward Deployed Engineer)**, **AI Agent**, **Go Backend & Full-Stack Engineer** based in **Nanjing, China**.

专注企业级 **AI Agent 应用落地、Go 后端架构与全栈工程开发**。

### 社区贡献 · Open Source Contributions

![5 个 PR 由其他维护者合并，已被 5 个项目采纳。共向 94 个开源项目提交 111 个 PR。](./assets/contributions.svg)

<sub>仅统计外部公开项目，合并数只计其他个人账号合并的 PR。　<a href="https://github.com/search?type=pullrequests&amp;q=is%3Apr+is%3Apublic+author%3Aleo-chen-ai+-user%3Aleo-chen-ai+-org%3Acorpdock-ai+-org%3AFelo-Inc+-org%3Asparticleinc+is%3Amerged">已合并记录</a> · <a href="https://github.com/search?type=pullrequests&amp;q=is%3Apr+is%3Apublic+author%3Aleo-chen-ai+-user%3Aleo-chen-ai+-org%3Acorpdock-ai+-org%3AFelo-Inc+-org%3Asparticleinc">全部 PR</a></sub>

**已合并的代表性修复**

- [LEANN #596](https://github.com/StarTrail-org/LEANN/pull/596) · 让同一个重音词在不同 Unicode 编码下返回一致的检索结果。
- [SenseVoice #406](https://github.com/QwenAudio/SenseVoice/pull/406) · 修复多语言语音转写时，标签之间的正文被误删的问题。
- [Goose3 #239](https://github.com/goose3/goose3/pull/239) · 修复网页解析时漏掉嵌套在 JSON-LD 数组中的文章的问题。

### Open Source · `@corpdock-ai`

<table>
  <tr>
    <td width="50%" valign="top">
      <h4><a href="https://github.com/corpdock-ai/corpdock">CorpDock（企坞）</a></h4>
      <sub><code>Go 1.26</code> · <code>React 19</code> · <code>PostgreSQL 17 + pgvector</code> · <code>Apache-2.0</code></sub>
      <br/><br/>
      面向中小企业的开源 AI 办公工作台，单台 4C8G 服务器通过 Docker Compose 3 分钟即可私有化部署。
      <ul>
        <li><b>大脑在外、沙盒在内</b>：Go 受信任控制面统一管理密钥、部门硬隔离、人工审批与预算熔断；代码分析与文件交付运行在断网容器沙箱（零密钥、闲置回收）。</li>
        <li><b>企业级 RAG 与工具生态</b>：多格式解析 + <code>pgvector</code> 混合重排与原文溯源；内置 33+ Agent 工具，支持 <code>MCP</code>、<code>SKILL.md</code> 与只读 SQL 接入。</li>
        <li><b>三端办公群融合</b>：同一后台打通飞书、钉钉、企业微信与 Web，权限随离职一键回收。</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h4><a href="https://github.com/corpdock-ai/dockbridge">DockBridge</a></h4>
      <sub><code>Kotlin</code> · <code>Go</code> · <code>WebSocket</code> · <code>Apache-2.0</code></sub>
      <br/><br/>
      100% 真开源、零 Hook 的企业微信自托管无障碍 IM 网关（原生 Android Kotlin 客户端 + Go 单二进制网关）。
      <ul>
        <li><b>原生零侵入架构</b>：基于 Android 官方 <code>AccessibilityService</code> 直读控件（无 Root / 无注入）+ Android 11+ 按需截屏，外置 JSON 控件规则支持热下发适配。</li>
        <li><b>高可靠自托管链路</b>：Go 多设备 WebSocket Hub + Token 鉴权，客户端采用单线程协程互斥队列与心跳保活，数据全程不经第三方云端。</li>
        <li><b>即插即用 Agent 桥接</b>：提供标准 REST / Webhook 接口，内置多模态桥接器直连 <b>CorpDock</b> 或任意 OpenAI 兼容接口。</li>
      </ul>
    </td>
  </tr>
</table>

### Tech Stack

- **Backend & Systems**：Go（高并发服务 / WebSocket Hub / RBAC 与审批控制面）、PostgreSQL + `pgvector`、Redis、REST / Webhook
- **AI & Agent Engineering**：AI Agent 编排、Hybrid RAG（父子分块 / 混合重排 / 原文溯源）、Tool Calling、`MCP`、断网容器沙箱、多模型路由
- **Frontend & Client**：TypeScript、React 19、原生 Android Kotlin（`AccessibilityService` / Coroutines）
- **Infra & DevOps**：Docker / Docker Compose、Linux、GitHub Actions CI、轻量私有化部署与运维审计

### Contact

- **WeChat / Phone（微信/手机同号）**：`15852906247`
- **Email**：[373471664@qq.com](mailto:373471664@qq.com)
- **Location**：南京（Nanjing, China）
- **Open Source**：[github.com/corpdock-ai](https://github.com/corpdock-ai)
