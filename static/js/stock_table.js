// 股票表格相关功能
class StockTable {
    constructor() {
        this.currentPage = 1;
        this.pageSize = 10;
        this.totalPages = 1;
        this.loading = false;
        this.tableBody = document.getElementById('stockTableBody');
        this.prevBtn = document.getElementById('prevPage');
        this.nextBtn = document.getElementById('nextPage');
        this.pageInfo = document.querySelector('.page-info');
        this.paginationContainer = document.querySelector('.pagination');

        this.initEventListeners();
        this.initPagination();
    }

    // 初始化事件监听
    initEventListeners() {
        if (this.prevBtn) {
            this.prevBtn.addEventListener('click', () => this.prevPage());
        }
        if (this.nextBtn) {
            this.nextBtn.addEventListener('click', () => this.nextPage());
        }

        // 添加搜索按钮事件监听
        const searchBtn = document.querySelector('.search-btn');
        if (searchBtn) {
            searchBtn.addEventListener('click', () => this.handleSearch());
        }

        // 添加回车键搜索
        const inputs = document.querySelectorAll('.search-group input');
        inputs.forEach(input => {
            input.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.handleSearch();
                }
            });
        });
    }

    // 初始化分页
    initPagination() {
        const paginationContainer = document.querySelector('.pagination');
        if (paginationContainer) {
            // 创建分页组件
            const pagination = new Vue({
                el: '.pagination',
                data: {
                    currentPage: 1,
                    pageSize: 10,
                    total: 0
                },
                template: `
                    <el-pagination
                        @current-change="handleCurrentChange"
                        @size-change="handleSizeChange"
                        :current-page.sync="currentPage"
                        :page-size="pageSize"
                        :total="total"
                        :page-sizes="[10, 20, 30, 50]"
                        layout="total, sizes, prev, pager, next, jumper">
                    </el-pagination>
                `,
                methods: {
                    handleCurrentChange(val) {
                        // 保持滚动位置
                        const tableTop = document.querySelector('.stock-table').offsetTop;
                        window.scrollTo({
                            top: tableTop - 20,
                            behavior: 'instant'
                        });
                        stockTable.loadStockData(val);
                    },
                    handleSizeChange(val) {
                        this.pageSize = val;
                        this.currentPage = 1;
                        stockTable.pageSize = val;
                        stockTable.loadStockData(1);
                    }
                }
            });
            this.paginationVM = pagination;
        }
    }

    // 处理搜索
    async handleSearch() {
    try {
        const codeInput = document.getElementById('stockCode');
        const nameInput = document.getElementById('stockName');
        const code = codeInput?.value.trim();
        const name = nameInput?.value.trim();
        if (!code &&!name) {
            await this.loadStockData(1);
            return;
        }
        let targetUrl;
        // 判断输入内容是否为六位数股票代码
        if (/^\d{6}$/.test(code)) {
            targetUrl = `https://quote.eastmoney.com/sh${code}.html`;
        } else {
            // 搜索新闻
            let searchQuery = '';
            if (code) {
                searchQuery += code;
            }
            if (name) {
                if (searchQuery) {
                    searchQuery += ' ';
                }
                searchQuery += name;
            }
            const encodedQuery = encodeURIComponent(searchQuery);
            targetUrl = `https://so.eastmoney.com/web/s?keyword=${encodedQuery}`;
        }
        window.open(targetUrl, '_blank');
        this.loading = true;
        this.showLoading();
        const params = new URLSearchParams();
        if (code) params.append('code', code);
        if (name) params.append('name', name);
        const response = await fetch(`${API_BASE_URL}/stocks/search?${params}`);
        if (!response.ok) {
            throw new Error('搜索失败，请稍后重试');
        }
        const data = await response.json();
        if (!data || data.length === 0) {
            this.showEmptyState('未找到匹配的股票');
        } else {
            const formattedData = data.map(stock => ({
                stock_code: stock.stock_code,
                stock_name: stock.stock_name,
                reason: stock.reason || '-',
                tech_advantage: stock.tech_advantage || '-',
                revenue: stock.revenue || '-',
                profit: stock.profit || '-',
                product_advantage: stock.product_advantage || '-',
                industry_position: stock.industry_position || '-'
            }));
            this.renderTable(formattedData);
            this.updatePagination(formattedData.length);
        }
        if (codeInput) codeInput.value = '';
        if (nameInput) nameInput.value = '';
    } catch (error) {
        console.error('搜索失败:', error);
        this.showError('搜索失败，请稍后重试');
    } finally {
        this.loading = false;
    }
}

    // 加载股票数据
    async loadStockData(page = 1) {
        console.log('Loading stock data for page:', page);
        try {
            this.loading = true;
            this.showLoading();

            const response = await fetch(`${API_BASE_URL}/stocks/analysis?page=${page}&size=${this.pageSize}`);

            if (!response.ok) {
                throw new Error('获取数据失败');
            }

            const data = await response.json();

            if (!data || data.length === 0) {
                this.showEmptyState();
                return;
            }

            // 处理数据格式
            const formattedData = data.map(stock => ({
                stock_code: stock.stock_code,
                stock_name: stock.stock_name,
                reason: stock.reason || '-',
                tech_advantage: stock.tech_advantage || '-',
                revenue: stock.revenue || '-',
                profit: stock.profit || '-',
                product_advantage: stock.product_advantage || '-',
                industry_position: stock.industry_position || '-'
            }));

            // 渲染表格数据
            this.renderTable(formattedData);
            this.updatePagination(data.total || formattedData.length);

            console.log('Received stock data:', data);

        } catch (error) {
            console.error('Failed to load stock data:', error);
            this.showError();
        } finally {
            this.loading = false;
        }
    }

    // 渲染表格
    renderTable(data) {
        if (!this.tableBody) {
            console.error('找不到表格体元素');
            return;
        }

        if (data.length === 0) {
            this.showEmptyState();
            return;
        }

        this.tableBody.innerHTML = data.map(stock => renderTableRow(stock)).join('');
    }

    // 显示加载状态
    showLoading() {
        if (this.tableBody) {
            this.tableBody.innerHTML = `
                <tr>
                    <td colspan="8">
                        <div class="loading-state">
                            <div class="loading-spinner"></div>
                            <div class="loading-text">正在加载数据，请稍候...</div>
                        </div>
                    </td>
                </tr>`;
        }
    }

    // 显示空状态
    showEmptyState(message = '暂无数据') {
        if (this.tableBody) {
            this.tableBody.innerHTML = `
                <tr>
                    <td colspan="8">
                        <div class="empty-state">
                            <i class="el-icon-document"></i>
                            <p>${message}</p>
                            <div class="empty-action">
                                <button class="refresh-btn" onclick="stockTable.loadStockData()">
                                    <i class="el-icon-refresh"></i>
                                    重新加载
                                </button>
                            </div>
                        </div>
                    </td>
                </tr>`;
        }
    }

    // 显示错误状态
    showError(message = '加载失败') {
        if (this.tableBody) {
            this.tableBody.innerHTML = `
                <tr>
                    <td colspan="8">
                        <div class="error-state">
                            <i class="el-icon-warning"></i>
                            <p>${message}</p>
                        </div>
                    </td>
                </tr>`;
        }
    }

    // 更新分页
    updatePagination(total) {
        if (this.paginationVM) {
            this.paginationVM.total = total;
        }
    }

    // 上一页
    prevPage() {
        if (this.currentPage > 1) {
            this.currentPage--;
            this.loadStockData(this.currentPage);
        }
    }

    // 下一页
    nextPage() {
        if (this.currentPage < this.totalPages) {
            this.currentPage++;
            this.loadStockData(this.currentPage);
        }
    }
}

// 创建实例并初始化
const stockTable = new StockTable();
document.addEventListener('DOMContentLoaded', () => {
    stockTable.loadStockData();
});

function renderTableRow(stock) {
    return `
        <tr>
            <td><span class="stock-code">${stock.stock_code}</span></td>
            <td><span class="stock-name">${stock.stock_name}</span></td>
            <td><span class="reason">${stock.reason || '-'}</span></td>
            <td><span class="tech-advantage">${stock.tech_advantage || '-'}</span></td>
            <td>
                <span class="${parseFloat(stock.revenue) >= 1000 ? 'revenue-up' : 'revenue-down'}">
                    ${stock.revenue || '-'}
                </span>
            </td>
            <td>
                <span class="${parseFloat(stock.profit) >= 300 ? 'profit-up' : 'profit-down'}">
                    ${stock.profit || '-'}
                </span>
            </td>
            <td><span class="product-advantage">${stock.product_advantage || '-'}</span></td>
            <td><span class="industry-position">${stock.industry_position || '-'}</span></td>
        </tr>
    `;
}

// 更新表格内容的函数
function updateTableContent(data) {
    const tableBody = document.getElementById('stockTableBody');
    if (!data || data.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="8" class="empty-state">
                    <div class="empty-icon">
                        <i class="fas fa-database"></i>
                    </div>
                    <div class="empty-text">暂无数据</div>
                </td>
            </tr>
        `;
        return;
    }

    tableBody.innerHTML = data.map(stock => renderTableRow(stock)).join('');
} 