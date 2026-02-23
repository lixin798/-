// 等待文档加载完成后再初始化 Vue 实例
document.addEventListener('DOMContentLoaded', () => {
    new Vue({
        el: '#searchApp',
        data() {
            return {
                mainQuery: '',
                advancedQuery: {
                    code: '',
                    name: '',
                    industry: ''
                },
                showAdvanced: false,
                loading: false,
                error: null,
                results: [],
                totalResults: 0,
                currentPage: 1,
                pageSize: 10,
                hasSearched: false,
                industries: [
                    { value: '1', label: '示例1网站' },
                    { value: '2', label: '示例2网站' },
                    { value: '3', label: '示例3网站' },
                    { value: '4', label: '示例4网站' }
                ],
                searchHistory: [],
                browseHistory: []
            }
        },
        methods: {
            // 切换高级搜索显示状态
            toggleAdvanced() {
                this.showAdvanced = !this.showAdvanced;
            },

            // 处理重置
            handleReset() {
                this.mainQuery = '';  // 清空搜索框
                this.hasSearched = false;  // 隐藏搜索结果
                this.error = null;  // 清除错误提示
                this.results = [];  // 清空结果
                this.totalResults = 0;  // 重置结果数量
            },

            // 处理搜索
            async handleMainSearch() {
    if (!this.mainQuery.trim()) {
        this.$message.warning('请输入搜索关键词');
        return;
    }
    this.loading = true;
    this.hasSearched = true;
    this.showAdvanced = false;
    try {
        let targetUrl;
        // 判断输入内容是否为六位数股票代码
        if (/^\d{6}$/.test(this.mainQuery)) {
            targetUrl = `https://quote.eastmoney.com/sh${this.mainQuery}.html`;
        } else {
            // 搜索新闻
            const searchQuery = encodeURIComponent(this.mainQuery);
            targetUrl = `https://so.eastmoney.com/web/s?keyword=${searchQuery}`;
        }
        window.open(targetUrl, '_blank');
        // 保留原有的本地搜索逻辑
        const response = await fetch(`${API_BASE_URL}/stocks/search?q=${encodeURIComponent(this.mainQuery)}`);
        if (!response.ok) {
            throw new Error('搜索失败');
        }
        const data = await response.json();
        this.results = data.map(item => ({
            name: item.name,
            link: item.link,
            latest_price: item.latest_price,
            change_amount: item.change_amount,
            change_rate: item.change_rate,
            open_price: this.formatStockPrice(item.open_price),
            highest_price: this.formatStockPrice(item.highest_price),
            lowest_price: this.formatStockPrice(item.lowest_price),
            previous_close: this.formatStockPrice(item.previous_close),
            amplitude: this.formatAmplitude(item.amplitude),
            latest_time: item.latest_time
        }));
        this.totalResults = this.results.length;
        this.addToHistory(this.mainQuery);
        this.mainQuery = '';
    } catch (error) {
        console.error('搜索失败:', error);
        this.error = '搜索失败，请稍后重试';
    } finally {
        this.loading = false;
    }
},

            // 格式化股票价格
            formatStockPrice(value) {
                if (!value || value === '0.00' || isNaN(value)) return '-';
                return Number(value).toFixed(2);
            },

            // 格式化百分比
            formatPercent(value) {
                if (!value || isNaN(value)) return '-';
                if (typeof value === 'string' && value.includes('%')) {
                    value = parseFloat(value);
                }
                return Number(value).toFixed(2);
            },

            // 检查是否有高级搜索条件
            hasAdvancedQuery() {
                return this.advancedQuery.code ||
                    this.advancedQuery.name ||
                    this.advancedQuery.industry;
            },

            // 搜索功能
            async search() {
                this.loading = true;
                this.error = null;
                this.hasSearched = true;

                try {
                    const params = {
                        query: this.mainQuery,
                        page: this.currentPage,
                        size: this.pageSize,
                        ...this.advancedQuery
                    };

                    const response = await API.searchStocks(params);
                    this.results = response.data;
                    this.totalResults = response.total;

                } catch (error) {
                    console.error('搜索失败:', error);
                    this.error = '搜索请求失败，请稍后重试';
                    this.results = [];
                    this.totalResults = 0;
                } finally {
                    this.loading = false;
                }
            },

            // 处理分页变化
            async handlePageChange(page) {
                this.currentPage = page;
                await this.search();
                // 滚动到结果区域顶部
                this.$nextTick(() => {
                    document.querySelector('.search-results').scrollIntoView({
                        behavior: 'smooth'
                    });
                });
            },

            // 查看详情
            viewDetail(item) {
                this.addToBrowseHistory(item);
                // 实现查看详情的逻辑
                console.log('查看详情:', item);
            },

            // 添加到搜索历史
            addToHistory(query) {
                if (!query) return;

                // 移除重复项
                const index = this.searchHistory.indexOf(query);
                if (index > -1) {
                    this.searchHistory.splice(index, 1);
                }

                // 添加到开头
                this.searchHistory.unshift(query);

                // 限制历史记录数量
                if (this.searchHistory.length > 10) {
                    this.searchHistory.pop();
                }

                // 保存到本地存储
                this.saveHistory();
            },

            // 使用历史记录项
            useHistoryItem(query) {
                this.mainQuery = query;
                this.handleMainSearch();
            },

            // 移除历史记录项
            removeHistoryItem(index) {
                this.searchHistory.splice(index, 1);
                this.saveHistory();
            },

            // 清空历史记录
            clearHistory() {
                this.$confirm('确定要清空所有搜索记录吗？', '提示', {
                    confirmButtonText: '确定',
                    cancelButtonText: '取消',
                    type: 'warning'
                }).then(() => {
                    this.searchHistory = [];
                    this.saveHistory();
                    this.$message.success('搜索记录已清空');
                }).catch(() => { });
            },

            // 保存历史记录到本地存储
            saveHistory() {
                localStorage.setItem('searchHistory', JSON.stringify(this.searchHistory));
            },

            // 从本地存储加载历史记录
            loadHistory() {
                const history = localStorage.getItem('searchHistory');
                if (history) {
                    this.searchHistory = JSON.parse(history);
                }
            },

            // 添加到浏览记录
            addToBrowseHistory(item) {
                const record = {
                    code: item.code,
                    name: item.name,
                    time: new Date().toLocaleString(),
                    price: item.latest_price,
                    change_rate: item.change_rate,
                    amplitude: item.amplitude
                };

                // 移除重复项
                this.browseHistory = this.browseHistory.filter(h => h.code !== record.code);

                // 添加到开头
                this.browseHistory.unshift(record);

                // 限制记录数量
                if (this.browseHistory.length > 20) {
                    this.browseHistory.pop();
                }

                // 保存到本地存储
                this.saveBrowseHistory();
            },

            // 查看历史记录详情
            viewHistoryDetail(item) {
                this.mainQuery = item.code;
                this.handleMainSearch();
            },

            // 清空浏览记录
            clearBrowseHistory() {
                this.$confirm('确定要清空所有浏览记录吗？', '提示', {
                    confirmButtonText: '确定',
                    cancelButtonText: '取消',
                    type: 'warning'
                }).then(() => {
                    this.browseHistory = [];
                    this.saveBrowseHistory();
                    this.$message.success('浏览记录已清空');
                }).catch(() => { });
            },

            // 保存浏览记录
            saveBrowseHistory() {
                try {
                    localStorage.setItem('browseHistory', JSON.stringify(this.browseHistory));
                    console.log('Saved browse history:', this.browseHistory);
                } catch (error) {
                    console.error('Error saving browse history:', error);
                }
            },

            // 从本地存储加载浏览记录
            loadBrowseHistory() {
                try {
                    const history = localStorage.getItem('browseHistory');
                    if (history) {
                        this.browseHistory = JSON.parse(history);
                        console.log('Loaded browse history:', this.browseHistory);
                    }
                } catch (error) {
                    console.error('Error loading browse history:', error);
                    this.browseHistory = [];
                }
            },

            // 获取价格显示样式
            getPriceClass(price, previousClose) {
                if (!price || !previousClose || price === '-' || previousClose === '-') {
                    return 'flat';
                }
                const currentPrice = parseFloat(price);
                const prevClose = parseFloat(previousClose);
                if (currentPrice > prevClose) {
                    return 'up';
                } else if (currentPrice < prevClose) {
                    return 'down';
                }
                return 'flat';
            },

            // 格式化振幅
            formatAmplitude(value) {
                if (!value || value === '-') return '-';
                // 移除可能存在的百分号
                value = value.toString().replace('%', '');
                if (isNaN(value)) return '-';
                return Number(value).toFixed(2) + '%';
            },

            // 处理股票链接点击
            handleStockClick(stock) {
                // 从链接中提取股票代码
                let code = '';
                if (stock.link) {
                    if (stock.link.includes('code=')) {
                        code = stock.link.split('code=')[1];
                    } else if (stock.link.includes('stock/')) {
                        code = stock.link.split('stock/')[1];
                    }
                }

                // 构造浏览记录对象
                const record = {
                    code: code || stock.name,  // 如果没有代码就用名称
                    name: stock.name,
                    time: new Date().toLocaleString(),
                    price: stock.latest_price,
                    change_rate: stock.change_rate,
                    amplitude: stock.amplitude
                };

                console.log('Clicked stock:', stock);  // 调试日志
                console.log('Created record:', record);  // 调试日志

                // 移除重复项
                this.browseHistory = this.browseHistory.filter(h => h.code !== record.code);

                // 添加到开头
                this.browseHistory.unshift(record);

                // 限制记录数量
                if (this.browseHistory.length > 20) {
                    this.browseHistory.pop();
                }

                // 保存到本地存储
                this.saveBrowseHistory();

                // 打开链接
                window.open(stock.link, '_blank');
            }
        },
        mounted() {
            this.loadHistory();
            this.loadBrowseHistory();
        }
    });
}); 