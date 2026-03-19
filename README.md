# AzureOps Teams Bot

这是一个给内部运维团队用的 Microsoft Teams Bot 测试版骨架。

当前版本先做两件事：

- 打通 Teams Bot 的命令式交互入口
- 预留 Azure VM / AKS 查询接口，默认使用 mock 数据联调

后续你拿到 Reader 身份或应用身份后，我们可以把 provider 从 `mock` 切到真实 Azure SDK 实现。

## 当前已支持命令

```text
/azure help
/azure scope
/azure vm list
/azure vm status <vm-name>
/azure vm cpu <vm-name> [1h|6h|24h]
/azure aks list
/azure aks health <cluster-name>
```

## 项目结构

```text
teamsbot/azureops/
├── appManifest/
│   └── manifest.json
├── src/azureops_bot/
│   ├── app.py
│   ├── bot.py
│   ├── command_router.py
│   ├── config.py
│   ├── models.py
│   └── providers/
│       ├── __init__.py
│       ├── base.py
│       └── mock.py
├── tests/
│   └── test_command_router.py
├── .env.example
└── pyproject.toml
```

## 本地启动

1. 创建虚拟环境

```bash
cd /Users/liushiyang/Desktop/Codex/teamsbot/azureops
python3 -m venv .venv
source .venv/bin/activate
```

2. 安装依赖

```bash
pip install -e ".[dev]"
```

如果后面要接 Azure SDK，再安装：

```bash
pip install -e ".[dev,azure]"
```

3. 配置环境变量

```bash
cp .env.example .env
```

先保留：

```env
AZUREOPS_PROVIDER=mock
```

如果你只是本地调命令，可以先不填真实的 `MICROSOFT_APP_ID` 和 `MICROSOFT_APP_PASSWORD`。

4. 启动服务

```bash
PYTHONPATH=src python3 -m azureops_bot.app
```

默认监听：

- `POST /api/messages`
- `GET /healthz`

## 接 Azure 的下一步

你把 Reader 身份准备好之后，我们下一步补一个真实 provider，建议顺序：

1. `scope`
   - 从配置读取允许访问的订阅和资源组
2. `vm list`
   - 走 Azure Resource Graph
3. `vm status`
   - 走 Compute Instance View
4. `vm cpu`
   - 走 Azure Monitor Metrics
5. `aks list` / `aks health`
   - 走 AKS Managed Cluster API + Monitor

## Teams 侧接入提醒

`appManifest/manifest.json` 里现在是占位值，真正接入前需要替换：

- `id`
- `botId`
- 图标文件
- `validDomains`

通常还需要：

- 在 Azure / Microsoft 365 里注册 Bot
- 把消息入口指向你的服务地址，例如 `/api/messages`
- 用 Teams Developer Portal 导入 manifest 测试

## 上传到 GitHub

如果你准备把这个项目单独传到 GitHub，建议把 `teamsbot/azureops` 作为一个独立仓库根目录。

推荐步骤：

```bash
cd /Users/liushiyang/Desktop/Codex/teamsbot/azureops
git init
git add .
git commit -m "Initial AzureOps Teams bot scaffold"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

不要提交这些内容：

- `.env`
- `.venv/`
- `__pycache__/`
- `.pytest_cache/`
- 本地生成的 Teams 打包产物

这些已经在 `.gitignore` 里处理好了。

## 在工作电脑部署

工作电脑拿到代码后，建议这样做：

```bash
git clone <your-github-repo-url>
cd azureops
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

然后在工作电脑本地填写真实配置：

- `MICROSOFT_APP_ID`
- `MICROSOFT_APP_PASSWORD`
- `AZUREOPS_PROVIDER`
- Azure Reader 或后续 Service Principal 对应配置

如果后面接入真实 Azure SDK，再执行：

```bash
pip install -e ".[dev,azure]"
```
