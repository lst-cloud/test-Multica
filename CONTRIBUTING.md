# Contributing to WordMemory

感谢你对 WordMemory 的兴趣！我们欢迎各种形式的贡献，包括代码、文档、Bug 报告和功能建议。

## 如何贡献

### 报告问题

如果你发现了 Bug 或有功能建议，请通过 GitHub Issues 提交：

1. 先搜索现有 Issue，避免重复提交
2. 使用清晰的标题和详细的描述
3. 如果是 Bug，请提供复现步骤、期望行为和实际行为
4. 如果涉及后端，请提供相关日志片段

### 提交代码

1. **Fork 仓库** 并克隆到本地
2. **创建分支**：`git checkout -b feat/your-feature-name`
3. **编写代码**：遵循现有代码风格
4. **编写测试**：确保新功能有测试覆盖，所有测试通过
5. **提交更改**：使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范
   ```
   feat: add user profile endpoint
   fix: correct token expiration check
   docs: update API documentation
   test: add refresh token edge cases
   ```
6. **推送到你的 Fork** 并创建 Pull Request

### 代码规范

#### Python（后端）

- 遵循 [PEP 8](https://peps.python.org/pep-0008/) 风格指南
- 使用类型注解
- 异步函数优先使用 `async`/`await`
- 测试使用 pytest，保持测试文件与源码对应

#### 微信小程序（前端）

- 遵循微信小程序官方开发规范
- 使用 ES6+ 语法
- 保持组件和页面的简洁性

## 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/lst-cloud/test-Multica.git
cd test-Multica

# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest -v

# 微信小程序
# 使用微信开发者工具打开 miniprogram/ 目录
```

## Pull Request 规范

- PR 标题使用 Conventional Commits 格式
- 在描述中说明改动原因和实现方式
- 确保 CI 检查通过
- 代码审查通过后由维护者合并

## 行为准则

- 尊重他人，保持友善和建设性
- 接受不同的观点和经验
- 关注对社区最有利的事情

再次感谢你的贡献！
