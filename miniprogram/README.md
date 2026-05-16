# WordMemory 微信小程序

WordMemory 的微信小程序前端端。

> ⚠️ 前端部分正在开发中，当前目录为预留结构。欢迎贡献代码！

## 技术栈

- [微信小程序原生框架](https://developers.weixin.qq.com/miniprogram/dev/framework/)
- 微信小程序云开发（可选）

## 目录结构（规划）

```
miniprogram/
├── pages/          # 页面目录
│   ├── index/      # 首页 / 单词学习页
│   ├── profile/    # 个人中心
│   └── login/      # 登录页
├── utils/          # 工具函数
│   └── request.js  # HTTP 请求封装（含 Token 自动刷新）
├── app.js          # 小程序入口
├── app.json        # 全局配置
├── app.wxss        # 全局样式
└── project.config.json # 项目配置
```

## 开发准备

1. 下载并安装 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 注册微信小程序账号，获取 `AppID`
3. 在微信开发者工具中导入 `miniprogram/` 目录
4. 在 `project.config.json` 中填入你的 `appid`

## API 对接说明

后端 API 基础地址：`https://your-domain.com/api`

核心接口：

| 接口 | 说明 |
|------|------|
| `POST /api/auth/wx-login` | 调用 `wx.login` 获取 code 后提交，换取 JWT Token |
| `POST /api/auth/refresh` | Token 即将过期时刷新 |
| `GET /api/auth/me` | 获取用户信息 |

### 请求封装示例

```javascript
// utils/request.js
const BASE_URL = 'https://your-domain.com';

function request(options) {
  return new Promise((resolve, reject) => {
    wx.request({
      ...options,
      url: BASE_URL + options.url,
      header: {
        ...options.header,
        'Authorization': `Bearer ${wx.getStorageSync('access_token')}`
      },
      success: (res) => {
        if (res.statusCode === 401) {
          // Token 过期，尝试刷新
          refreshToken().then(() => {
            return request(options);
          }).catch(reject);
        } else if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data);
        } else {
          reject(res);
        }
      },
      fail: reject
    });
  });
}
```

## 本地联调

开发阶段可以使用后端 Mock 模式，无需配置真实微信凭证：

1. 启动本地后端：`cd backend && uvicorn app.main:app --reload`
2. 在微信开发者工具中设置「不校验合法域名」
3. 将 API 基础地址改为 `http://127.0.0.1:8000`

## 贡献

如果你熟悉微信小程序开发，欢迎参与前端实现！请参考项目根目录的 [CONTRIBUTING.md](../CONTRIBUTING.md)。
