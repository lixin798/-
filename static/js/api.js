// API接口配置
const API_BASE_URL = 'http://localhost:5000/api';  // API基础路径

const API = {
    // 获取政策消息列表
    getMessages: async () => {
        try {
            console.log('Fetching policy news...');
            const response = await fetch(`${API_BASE_URL}/policy_news`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Failed to fetch policy news:', error);
            throw error;
        }
    },

    // 搜索政策消息
    searchMessages: async (query) => {
        try {
            const response = await fetch(`${API_BASE_URL}/policy_news/search?q=${encodeURIComponent(query)}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('搜索政策消息失败:', error);
            throw error;
        }
    },

    // 获取股票相关新闻
    getStockNews: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/stock_news`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('获取股票新闻失败:', error);
            throw error;
        }
    },

    // 获取最新消息
    getLatestMessages: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/messages/latest`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('获取最新消息失败:', error);
            throw error;
        }
    },

    // 涨停分析相关接口
    // 获取股票列表数据
    getStockList: async (params) => {
        try {
            const queryString = new URLSearchParams(params).toString();
            const response = await fetch(`${API_BASE_URL}/stocks?${queryString}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('获取股票列表失败:', error);
            throw error;
        }
    },

    // 搜索股票
    searchStocks: async (params) => {
        try {
            const queryString = new URLSearchParams(params).toString();
            const response = await fetch(`${API_BASE_URL}/stocks/search?${queryString}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('搜索股票失败:', error);
            throw error;
        }
    },

    // 获取营收数据
    getRevenueData: async (stockCode) => {
        try {
            const response = await fetch(`${API_BASE_URL}/stocks/${stockCode}/revenue`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('获取营收数据失败:', error);
            throw error;
        }
    },

    // 获取技术创新数据
    getTechInnovationData: async (stockCode) => {
        try {
            const response = await fetch(`${API_BASE_URL}/stocks/${stockCode}/tech-innovation`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('获取技术创新数据失败:', error);
            throw error;
        }
    },

    // 获取风险预警数据
    getRiskWarningData: async (stockCode) => {
        try {
            const response = await fetch(`${API_BASE_URL}/stocks/${stockCode}/risk-warning`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('获取风险预警数据失败:', error);
            throw error;
        }
    },

    // 系统设置相关接口
    // 获取用户添加的股票列表
    getUserStocks: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/settings/stocks`);
            if (!response.ok) {
                throw new Error('获取股票列表失败');
            }
            return await response.json();
        } catch (error) {
            console.error('获取股票列表失败:', error);
            throw error;
        }
    },

    // 添加股票
    addStock: async (stockData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/settings/stocks`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(stockData)
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || '添加失败');
            }

            return await response.json();
        } catch (error) {
            console.error('添加股票失败:', error);
            throw error;
        }
    },

    // 删除股票
    deleteStock: async (code) => {
        try {
            const response = await fetch(`${API_BASE_URL}/settings/stocks/${code}`, {
                method: 'DELETE'
            });
            if (!response.ok) {
                throw new Error('删除失败');
            }
            return await response.json();
        } catch (error) {
            console.error('删除股票失败:', error);
            throw error;
        }
    },

    // 更新股票
    updateStock: async (code, stockData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/settings/stocks/${code}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(stockData)
            });
            if (!response.ok) {
                throw new Error('更新失败');
            }
            return await response.json();
        } catch (error) {
            console.error('更新股票失败:', error);
            throw error;
        }
    },

    // 获取股票优先级设置
    getStockPriorities: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/settings/priorities`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('获取股票优先级失败:', error);
            throw error;
        }
    },

    // 更新股票优先级
    updateStockPriorities: async (priorities) => {
        try {
            const response = await fetch(`${API_BASE_URL}/settings/priorities`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(priorities)
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            return await response.json();
        } catch (error) {
            console.error('更新股票优先级失败:', error);
            throw error;
        }
    },

    runCrawler: async () => {
        const response = await fetch(`${API_BASE_URL}/run-crawler`, {
            method: 'POST'
        });
        return response;
    }
}; 