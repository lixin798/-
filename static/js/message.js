new Vue({
    el: '#messageApp',
    data() {
        return {
            searchQuery: '',
            // 添加分页相关数据
            policyCurrentPage: 1,
            stockCurrentPage: 1,
            pageSize: 10,
            // 原始数据列表
            policyList: [],
            stockNews: [],
            // 过滤后的数据列表
            filteredPolicyList: [],
            filteredStockNews: [],
            loading: false,
            error: null,
            // 自动更新定时器
            autoUpdateTimer: null,
            dialogVisible: false,
            dialogMessage: ''
        }
    },
    computed: {
        // 计算当前页的政策数据
        currentPolicyData() {
            console.log('Computing policy data:', {
                total: this.filteredPolicyList.length,
                page: this.policyCurrentPage,
                pageSize: this.pageSize
            });
            const start = (this.policyCurrentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.filteredPolicyList.slice(start, end);
        },
        // 计算当前页的股票信息数据
        currentStockNews() {
            console.log('Computing stock news:', {
                total: this.filteredStockNews.length,
                page: this.stockCurrentPage,
                pageSize: this.pageSize
            });
            const start = (this.stockCurrentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.filteredStockNews.slice(start, end);
        },
        // 计算总页数
        totalPolicyPages() {
            return Math.ceil(this.filteredPolicyList.length / this.pageSize);
        },
        totalStockPages() {
            return Math.ceil(this.filteredStockNews.length / this.pageSize);
        },
        // 是否显示分页
        showPolicyPagination() {
            const show = this.filteredPolicyList.length > this.pageSize;
            console.log('Show policy pagination:', show, this.filteredPolicyList.length);
            return show;
        },
        showStockPagination() {
            const show = this.filteredStockNews.length > this.pageSize;
            console.log('Show stock pagination:', show, this.filteredStockNews.length);
            return show;
        }
    },
    methods: {
        // 格式化日期
        formatDate(dateStr) {
            const date = new Date(dateStr);
            return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
        },
        processPolicyData(data) {
            return data.map(item => ({
                ...item,
                title: item.title || '无标题',
                date: item.date ? this.formatDate(item.date) : '未知时间',
                content: item.content || '无内容',
                website: item.website || '未知来源',
                source_url: item.source_url || '#',
                module: item.module || '未分类',
                isPriority: item.priority === 1
            }));
        },
        processStockNews(data) {
            return data.map(item => ({
                ...item,
                title: item.title || '无标题',
                link: item.link || '#',
                time: item.time ? this.formatDate(item.time) : '未知时间',
                category: item.category || '股票新闻',
                isPriority: item.priority === 1
            }));
        },
        async initData() {
            const loading = this.$loading({
                lock: true,
                text: '正在加载数据...',
                spinner: 'el-icon-loading',
                background: 'rgba(0, 0, 0, 0.7)'
            });

            try {
                this.loading = true;
                const [policyResponse, stockNewsResponse] = await Promise.all([
                    API.getMessages(),
                    API.getStockNews()
                ]);

                if (!policyResponse || !Array.isArray(policyResponse)) {
                    throw new Error('政策新闻数据格式错误');
                }

                if (!stockNewsResponse || !Array.isArray(stockNewsResponse)) {
                    throw new Error('股票新闻数据格式错误');
                }

                // 处理政策新闻数据
                this.policyList = this.processPolicyData(policyResponse);
                
                // 处理股票新闻数据
                this.stockNews = this.processStockNews(stockNewsResponse);

                // 更新过滤后的列表
                this.filteredPolicyList = [...this.policyList];
                this.filteredStockNews = [...this.stockNews];

            } catch (error) {
                console.error('数据加载失败:', error);
                this.$message.error(error.message || '数据加载失败，请稍后重试');
            } finally {
                loading.close();
                this.loading = false;
            }
        },

        // 处理政策分页变化
        handlePolicyPageChange(page) {
            console.log('Policy page changed to:', page);
            this.policyCurrentPage = page;
        },

        // 处理股票分页变化
        handleStockPageChange(page) {
            console.log('Stock page changed to:', page);
            this.stockCurrentPage = page;
        },

        // 搜索时重置分页
        handleSearch() {
            if (!this.searchQuery.trim()) {
                this.filteredPolicyList = [...this.policyList];
                this.filteredStockNews = [...this.stockNews];
            } else {
                const query = this.searchQuery.toLowerCase();
                this.filteredPolicyList = this.policyList.filter(item =>
                    item.title.toLowerCase().includes(query) ||
                    item.content.toLowerCase().includes(query) ||
                    item.website.toLowerCase().includes(query)
                );

                this.filteredStockNews = this.stockNews.filter(item =>
                    item.title.toLowerCase().includes(query) ||
                    item.category.toLowerCase().includes(query)
                );
            }

            // 重置分页到第一页
            this.policyCurrentPage = 1;
            this.stockCurrentPage = 1;
        },

        // 添加重置搜索方法
        resetSearch() {
            this.searchQuery = '';
            this.filteredPolicyList = [...this.policyList];
            this.filteredStockNews = [...this.stockNews];
            this.policyCurrentPage = 1;
            this.stockCurrentPage = 1;
        },

        // 刷新数据
        refreshMessages() {
            this.loading = true;
            this.dialogMessage = '正在执行爬虫任务,请稍候...';
            this.dialogVisible = true;

            // 调用后端API执行爬虫任务
            fetch('/api/refresh_messages', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                this.loading = false;
                if(data.success) {
                    this.dialogMessage = '数据更新成功!';
                    // 重新加载消息数据
                    this.initData();
                } else {
                    this.dialogMessage = '数据更新失败: ' + data.error;
                }
            })
            .catch(error => {
                this.loading = false;
                this.dialogMessage = '执行出错: ' + error;
            });
        },

        // 启动自动更新
        startAutoUpdate() {
            this.autoUpdateTimer = setInterval(() => {
                this.initData();
            }, 360000); // 每小时更新一次
        },

        // 停止自动更新
        stopAutoUpdate() {
            if (this.autoUpdateTimer) {
                clearInterval(this.autoUpdateTimer);
                this.autoUpdateTimer = null;
            }
        }
    },
    mounted() {
        console.log('Component mounted');
        this.initData();
        this.startAutoUpdate();
    },
    beforeDestroy() {
        this.stopAutoUpdate();
    },
    watch: {
        policyList: {
            handler(newVal) {
                console.log('Policy list updated:', newVal);
            },
            deep: true
        },
        stockNews: {
            handler(newVal) {
                console.log('Stock news updated:', newVal);
            },
            deep: true
        }
    }
});