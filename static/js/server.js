const express = require('express');
const path = require('path');
const app = express();

// 修改静态文件路径，指向项目根目录
app.use(express.static(path.join(__dirname, '../../')));

// 所有路由都返回 index.html
app.get('*', (req, res) => {
    res.sendFile(path.join(__dirname, '../../templates/index.html'));
});

// 启动服务器
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server is running on http://localhost:${PORT}`);
}); 