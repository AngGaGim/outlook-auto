<div align="center">

# outlook-auto 📧

---

本项目通过Microsoft Graph Api 和 Oauth 操作 Outlook 邮件。

</div>

## 功能特性 🎯
- [x] 支持接收和读取邮件内容
- [x] 支持发送邮件
- [x] 支持将邮件内容转换为 QA 语料库

---

## 前置条件
- 拥有 Microsoft 账号及 Outlook 邮箱权限
- 在 Azure 门户注册应用程序以获取 OAuth token
- 配置 Python 环境，安装所需库（msgraph-sdk、requests 等）


---

## 操作步骤

### 1. 获取 Token
⚠️ Microsoft 已停止支持直接使用账号密码进行 IMAP 协议连接，需通过 OAuth 获取 token
#### 方法 1：委托式获取 Token（手动）
1. 访问 [Microsoft Graph Explorer](https://developer.microsoft.com/en-us/graph/graph-explorer)
2. 登录并生成具有 `Mail.ReadWrite` 权限的 token

#### 方法 2：应用程序获取 Token（程序化）
1. 在 Azure 门户注册一个应用程序。
2. 为应用授予 `Mail.ReadWrite` 权限
3. 使用客户端凭据流获取 token

---

### 2. 邮件操作

#### 方法 1：Microsoft Graph API
- **文档**：参考 [Microsoft Graph API 文档](https://docs.microsoft.com/en-us/graph/api/resources/mail-api-overview)
- **测试**：通过 Graph Explorer 测试 API
- **示例**：使用 `/me/messages` 端点获取邮件

#### 方法 2：Microsoft Graph SDK
- 使用 Python SDK（`msgraph-sdk`）。
- 示例代码：参考 [msgraph-training-python](https://github.com/microsoftgraph/msgraph-training-python)

---

### 3. 数据处理流程

```mermaid
flowchart TD
    subgraph step1["步骤 1：获取并解析邮件"]
        fetch["使用 Graph API 获取原始邮件数据"] --> to_json["将响应数据转换为 JSON 格式"]
    end

    subgraph step2["步骤 2：数据过滤"]
        f1["排除单条会话邮件（无回复）"] --> f2["删除 HTML 中的无关元素（表格、广告插图等）"]
        f2 --> f3["排除会话数 ≥ 2 且最后一条为转发的邮件"]
        f3 --> f4["处理并合并类型为转发但不显示原始内容的邮件"]
    end

    subgraph step3["步骤 3：转换为对话格式"]
        to_conv["将邮件会话转换为 JSON 对话格式"] --> llm["使用 LLM 批量提取 QA 对"]
        llm --> to_csv["保存为 CSV 文件（包含列：Question、Answer）"]
    end

    subgraph step4["步骤 4：去重与输出"]
        dedup["对 QA 对进行哈希处理，移除重复项"] --> output[("输出语料文件：qa_corpus.csv")]
    end

    to_json --> f1
    f4 --> to_conv
    to_csv --> dedup
```
