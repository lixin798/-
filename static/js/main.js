// 导航相关功能
document.addEventListener('DOMContentLoaded', function () {
    // 导航链接点击事件
    const navLinks = document.querySelectorAll('.nav-links li');
    navLinks.forEach(link => {
        link.addEventListener('click', function () {
            // 移除所有active类
            navLinks.forEach(l => l.classList.remove('active'));
            // 添加active类到当前点击的链接
            this.classList.add('active');

            // 切换页面显示
            const pageId = this.getAttribute('data-page');
            switchPage(pageId);
        });
    });

    // 初始化页面状态
    initializePageState();
});

// 初始化页面状态
function initializePageState() {
    // 获取当前页面状态
    const currentPage = getCurrentPage();
    // 切换到对应页面
    switchPage(currentPage);
    // 设置对应导航项为激活状态
    setActiveNavItem(currentPage);
}

// 获取当前页面
function getCurrentPage() {
    // 这里可以根据URL或本地存储获取当前页面状态
    return localStorage.getItem('currentPage') || 'message';
}

// 设置激活的导航项
function setActiveNavItem(pageId) {
    const navLinks = document.querySelectorAll('.nav-links li');
    navLinks.forEach(link => {
        if (link.getAttribute('data-page') === pageId) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

// 切换页面显示
function switchPage(pageId) {
    // 保存当前页面状态
    localStorage.setItem('currentPage', pageId);

    // 隐藏所有页面
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.classList.remove('active'));

    // 显示目标页面
    const targetPage = document.getElementById(pageId);
    if (targetPage) {
        targetPage.classList.add('active');

        // 根据页面类型初始化不同的功能
        switch (pageId) {
            case 'message':
                initMessagePage();
                break;
            case 'stock':
                initStockPage();
                break;
            case 'search':
                initSearchPage();
                break;
            case 'settings':
                initSettingsPage();
                break;
        }
    }
}

// 初始化消息页面
async function initMessagePage() {
    try {
        const messages = await API.getLatestMessages();
        // 移除 updateMessageList 调用
        // 直接更新 DOM 或使用 Vue 的数据绑定
        const messageList = document.querySelector('.message-list');
        if (messageList && messages.length > 0) {
            messageList.innerHTML = messages.map(msg => `
                <div class="message-item">
                    <h3>${msg.title}</h3>
                    <p>${msg.content}</p>
                    <span>${msg.date}</span>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('初始化消息页面失败:', error);
    }
}

// 初始化股票分析页面
async function initStockPage() {
    try {
        // 初始化股票表格
        await stockTable.loadStockData();
        // 初始化图表
        await initCharts();
    } catch (error) {
        console.error('初始化股票页面失败:', error);
        showError('stock');
    }
}

// 初始化搜索页面
function initSearchPage() {
    // 预留搜索页面初始化逻辑
}

// 初始化设置页面
async function initSettingsPage() {
    try {
        // 获取用户设置
        const settings = await API.getUserStocks();
        // 更新设置界面
        updateSettingsUI(settings);
    } catch (error) {
        console.error('初始化设置页面失败:', error);
        showError('settings');
    }
}

// 显示错误信息
function showError(pageId, message = '加载失败，请稍后重试') {
    const errorContainer = document.querySelector(`#${pageId} .error-container`);
    if (errorContainer) {
        errorContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <p>${message}</p>
                <button onclick="retryLoad('${pageId}')">重试</button>
            </div>
        `;
        errorContainer.style.display = 'block';
    }
}

// 重试加载
function retryLoad(pageId) {
    switch (pageId) {
        case 'message':
            initMessagePage();
            break;
        case 'stock':
            initStockPage();
            break;
        case 'search':
            initSearchPage();
            break;
        case 'settings':
            initSettingsPage();
            break;
    }
}

// 移动端菜单切换
function toggleMobileMenu() {
    const sidebar = document.querySelector('.sidebar');
    const overlay = document.querySelector('.mobile-overlay');

    sidebar.classList.toggle('active');
    overlay.classList.toggle('active');
}

// 侧边栏折叠切换
function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    const mainContent = document.querySelector('.main-content');

    sidebar.classList.toggle('collapsed');
    mainContent.classList.toggle('expanded');
} 