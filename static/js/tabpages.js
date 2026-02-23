// 控制面板
document.addEventListener('DOMContentLoaded', function () {
    const buttons = document.querySelectorAll('.tab-button');
    const panes = document.querySelectorAll('.tab-pane');
  
    buttons.forEach(button => {
      button.addEventListener('click', function () {
        // 移除所有按钮的 active 类
        buttons.forEach(btn => btn.classList.remove('active'));
        // 添加当前按钮的 active 类
        button.classList.add('active');
  
        // 获取当前按钮对应的 tab-id
        const targetTab = button.getAttribute('data-tab');
  
        // 移除所有内容面板的 active 类
        panes.forEach(pane => pane.classList.remove('active'));
        // 显示目标内容面板
        document.getElementById(targetTab).classList.add('active');
      });
    });
  });
// 定义刷新按钮的点击事件处理函数
function refreshCurrentTab() {
    // 保存当前滚动位置到 sessionStorage
    const currentScrollPosition = window.scrollY;
    sessionStorage.setItem('scrollPosition', currentScrollPosition);
  
    // 使用 Fetch API 向后端发送请求
    fetch('http://localhost:5000/api/refresh_messages', { // 替换为你的后端接口地址
        method: 'POST', // 使用 POST 请求
        headers: {
            'Content-Type': 'application/json' // 设置请求头
        },
        body: JSON.stringify({}) // 可以传递额外的数据
    })
    .then(response => response.json()) // 解析响应数据
    .then(data => {
        console.log('爬虫启动状态:', data);
        alert('爬虫已启动！'); // 提示用户
  
        // 刷新页面
        location.reload();
    })
    .catch(error => {
        console.error('启动爬虫时出错:', error);
        alert('启动爬虫失败，请稍后再试！');
    });
  }
  
  // 页面加载时恢复滚动位置
  window.addEventListener('load', () => {
    const savedScrollPosition = sessionStorage.getItem('scrollPosition');
    if (savedScrollPosition !== null) {
      window.scrollTo(0, parseInt(savedScrollPosition));
      sessionStorage.removeItem('scrollPosition'); // 清除存储的滚动位置
    }
  });

// 涨停股池部分
new Vue({
  el: '#tab1',
  data() {
      return {
          stockData: [], // 表格数据
          loading: true, // 加载状态
          currentPage: 1, // 当前页码
          pageSize: 10, // 每页显示条数
      };
  },
  computed: {
      // 计算当前页的数据
      paginatedStockList() {
          const start = (this.currentPage - 1) * this.pageSize;
          const end = start + this.pageSize;
          return this.stockData.slice(start, end);
      },
  },
  
  methods: {
    async fetchStockData() {
      this.loading = true;
      try {
          const response = await fetch('http://localhost:5000/api/settings/Limit_up_stock_pool');
          if (!response.ok) {
              throw new Error(`HTTP error! status: ${response.status}`);
          }
          const data = await response.json();
          // 对数据按 serialNumber 排序
          this.stockData = data.sort((a, b) => a.serialNumber - b.serialNumber);
          console.log('Fetched Data:', data);
      } catch (error) {
          console.error('获取数据失败:', error);
          this.stockData = [];
      } finally {
          this.loading = false;
      }
  },
      handlePageChange(page) {
          this.currentPage = page; // 更新当前页码
      },
      cellStyle({ row, column, rowIndex, columnIndex }) {
          const prop = column.property;  
           // 根据列的属性名判断是否是 "代码" 或 "名称" 列
           if (column.property === 'stockCode' || column.property === 'stockName') {
            return { color: '#003398' }; // 
        }
         // 判断是否需要应用颜色规则
         if (
          ['priceChangeRate', 'latestPrice'].includes(prop)
      ) {
          const value = parseFloat(row[prop]);
          if (value > 0) {
              return { color: 'red' }; // 大于零为红色
          } else if (value < 0) {
              return { color: 'green' }; // 小于零为绿色
          }
      }
  },
  },
  
  mounted() {
      this.fetchStockData(); // 页面加载时自动获取数据
  },
});
  // 个股资金部分
  new Vue({
    el: '#tab2',
  data() {
    return {
      stockData: [], // 表格数据
      loading: true, // 加载状态
      currentPage: 1, // 当前页码
      pageSize: 10, // 每页显示条数
    };
  },
  computed: {
    // 计算当前页的数据
    paginatedStockList() {
      const start = (this.currentPage - 1) * this.pageSize;
      const end = start + this.pageSize;
      return this.stockData.slice(start, end);
    },
  },
  methods: {
    async fetchStockData() {
      this.loading = true; // 显示加载动画
      try {
        const response = await fetch('http://localhost:5000/api/settings/gegu'); // 替换为你的 Flask API 地址
        const data = await response.json();
        this.stockData = data; // 将返回的数据赋值给 stockData
      } catch (error) {
        console.error('获取数据失败:', error);
        this.stockData = []; // 如果请求失败，清空数据
      } finally {
        this.loading = false; // 数据加载完成后关闭加载动画
      }
    },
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
    },
    handlePageChange(page) {
      this.currentPage = page; // 更新当前页码
    },
    cellStyle({ row, column, rowIndex, columnIndex }) {
      // 获取当前列的字段名
      const prop = column.property;
      // 判断是否需要应用颜色规则
      if (
        ['today_change','latest_price', 'today_net_inflow', 'today_net_inflow_amount', 
         'today_super_large_net_inflow_ratio', 'today_super_large_net_inflow','today_large_net_inflow', 
         'today_large_net_inflow_ratio', 'today_medium_net_inflow', 
         'today_medium_net_inflow_ratio', 'today_small_net_inflow', 
         'today_small_net_inflow_ratio'].includes(prop)
      ) {
        const value = parseFloat(row[prop]); // 将值转换为数字
        if (value > 0) {
          return { color: 'red' }; // 大于零为红色
        } else if (value < 0) {
          return { color: 'green' }; // 小于零为绿色
        }
      }
      // 默认返回空对象（不改变样式）
      return {};
    },
  // 格式化为以“亿”为单位，保留两位小数
  formatToBillions(row, column, cellValue) {
    console.log("row:", row); // 调试日志
    console.log("column:", column);
    console.log("cellValue:", cellValue);
  
    const value = typeof cellValue === 'number' ? cellValue : parseFloat(cellValue);
  
    if (!isNaN(value)) {
      const isNegative = value < 0; // 判断是否为负数
      const absValue = Math.abs(value); // 获取绝对值
  
      let formattedValue;
  
      if (absValue >= 100000000) { // 如果绝对值大于等于 1 亿
        formattedValue = (absValue / 1000000000).toFixed(2) + '亿';
      } else if (absValue >= 10000) { // 如果绝对值大于等于 1 万但小于 1 亿
        formattedValue = (absValue / 10000).toFixed(2) + '万';
      } else { // 如果绝对值小于 1 万
        formattedValue = `${absValue}`;
      }
  
      return isNegative ? `-${formattedValue}` : formattedValue; // 如果是负数，添加负号
    }
    return cellValue; // 如果不是数字或无效数字，直接返回原值
  },
    // 格式化函数：保留两位小数（最新价）
    formatToTwoDecimals(row, column, cellValue) {
      if (typeof cellValue === 'number') {
        return cellValue.toFixed(2); // 保留两位小数
      }
      return cellValue; // 如果不是数字，直接返回原值
    },
     // 格式化函数：将数值转换为百分数，并保留两位小数（今日涨跌幅）
     formatToPercentage(row, column, cellValue) {
      if (typeof cellValue === 'number') {
        const percentageValue = (cellValue * 100).toFixed(2); // 转换为百分数并保留两位小数
        return `${percentageValue}%`;
      }
      return cellValue; // 如果不是数字，直接返回原值
    },
    
  },
  mounted() {
    this.fetchStockData(); // 页面加载时自动获取数据
  },
  });
  // 板块资金流
  new Vue({
    el: '#vue-tab3', // 挂载到整个标签页容器
    data() {
        return {
            activeName: 'industry', // 默认选中“行业资金流”标签
            industryData: [], // 行业资金流数据
            conceptData: [], // 概念资金流数据
            regionData: [], // 地域资金流数据
            loading: false, // 加载状态
            currentPage: 1, // 当前页码
            pageSize: 10, // 每页显示条数
        };
    },
    computed: {
        // 计算当前页的数据
        paginatedIndustryData() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.industryData.slice(start, end);
        },
        paginatedConceptData() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.conceptData.slice(start, end);
        },
        paginatedRegionData() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.regionData.slice(start, end);
        },
    },
    methods: {
        isActiveTab(tabName) {
            return this.activeName === tabName; // 判断当前激活的标签页
        },
        handleTabClick(tab) {
            console.log('切换到标签:', tab.name);
            this.loading = true; // 显示加载动画
            if (tab.name === 'industry') {
                this.fetchIndustryData(); // 切换到“行业资金流”时加载数据
            } else if (tab.name === 'concept') {
                this.fetchConceptData(); // 切换到“概念资金流”时加载数据
            } else if (tab.name === 'region') {
                this.fetchRegionData(); // 切换到“地域资金流”时加载数据
            }
        },
        async fetchData(apiUrl, targetDataArray) {
            try {
                const response = await fetch(apiUrl);
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                const data = await response.json();
                const uniqueData = Array.from(new Set(data.map(JSON.stringify)), JSON.parse);
                targetDataArray.splice(0, targetDataArray.length, ...uniqueData); // 更新目标数据数组
            } catch (error) {
                console.error('获取数据失败:', error);
            } finally {
                this.loading = false; // 数据加载完成后关闭加载动画
            }
        },
        fetchIndustryData() {
            this.fetchData('http://localhost:5000/api/settings/industry_sector', this.industryData);
        },
        fetchConceptData() {
            this.fetchData('http://localhost:5000/api/settings/concept_sector', this.conceptData);
        },
        fetchRegionData() {
            this.fetchData('http://localhost:5000/api/settings/region_sector', this.regionData);
        },
        handlePageChange(page) {
            this.currentPage = page; // 更新当前页码
        },
        formatCellStyle({ row, column, rowIndex, columnIndex }) {
            const prop = column.property;

            if (
                ['todayChange', 'todayNetInflow', 'todayNetInflowRatio', 
                 'todaySuperLargeNetInflowRatio', 'todaySuperLargeNetInflow', 
                 'todayLargeNetInflow','todayLargeNetInflowRatio', 'todayMediumNetInflow','todayMediumNetInflowRatio',
                 'todaySmallNetInflow', 'todaySmallNetInflowRatio'
                ].includes(prop)
            ) {
                const value = parseFloat(row[prop]);
                if (value > 0) {
                    return { color: 'red' }; // 大于零为红色
                } else if (value < 0) {
                    return { color: 'green' }; // 小于零为绿色
                }
            }

            return {};
        },
        formatToPercentage(row, column, cellValue) {
            let value = parseFloat(cellValue);
            if (!isNaN(value)) {
                return `${(value * 100).toFixed(2)}%`;
            }
            return cellValue;
        },
        formatToBillions(row, column, cellValue) {
            let value = parseFloat(cellValue);
            if (!isNaN(value)) {
                return `${(value / 1e8).toFixed(2)} 亿`;
            }
            return cellValue;
        },
    },
    mounted() {
        this.fetchIndustryData(); // 页面加载时默认加载“行业资金流”数据
    },
});
  // 主力排名4
  new Vue({
    el: '#tab4',
    data() {
        return {
            stockData: [], // 表格数据
            loading: true, // 加载状态
            currentPage: 1, // 当前页码
            pageSize: 10, // 每页显示条数
        };
    },
    computed: {
        // 计算当前页的数据
        paginatedStockList() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.stockData.slice(start, end);
        },
    },
    methods: {
        async fetchStockData() {
            this.loading = true; // 显示加载动画
            try {
                const response = await fetch('http://localhost:5000/api/settings/main_ranking'); // 替换为你的 Flask API 地址
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                const data = await response.json();
                this.stockData = data; // 将返回的数据赋值给 stockData
                console.log('Fetched Data:', data); // 调试输出数据
            } catch (error) {
                console.error('获取数据失败:', error);
                this.stockData = []; // 如果请求失败，清空数据
            } finally {
                this.loading = false; // 数据加载完成后关闭加载动画
            }
        },
        handlePageChange(page) {
            this.currentPage = page; // 更新当前页码
        },
        cellStyle({ row, column, rowIndex, columnIndex }) {
            const prop = column.property;

            // 判断是否需要应用颜色规则
            if (
                ['latestPrice', 'todayMainForceRatio', 'todayPriceChange', 
                 'fiveDayMainForceRatio', 'fiveDayPriceChange', 
                 'tenDayMainForceRatio', 'tenDayPriceChange'].includes(prop)
            ) {
                const value = parseFloat(row[prop]);
                if (value > 0) {
                    return { color: 'red' }; // 大于零为红色
                } else if (value < 0) {
                    return { color: 'green' }; // 小于零为绿色
                }
            }

            // 默认返回空对象（不改变样式）
            return {};
        },
        formatToTwoDecimals(row, column, cellValue) {
            if (typeof cellValue === 'number') {
                return cellValue.toFixed(2); // 保留两位小数
            }
            return cellValue; // 如果不是数字，直接返回原值
        },
       // 格式化函数：将数值转换为百分数，并保留两位小数（今日涨跌幅）
       formatToPercentage(row, column, cellValue) {
        let value = parseFloat(cellValue); // 将字符串转换为数值
        if (!isNaN(value)) {
            const percentageValue = (value * 100).toFixed(2); // 转换为百分数并保留两位小数
            return `${percentageValue}%`;
        }
        return cellValue; // 如果无法转换为数值，直接返回原值
    },
    },
    mounted() {
        this.fetchStockData(); // 页面加载时自动获取数据
    },
});
// 新股日历5
new Vue({
  el: '#tab5',
  data() {
      return {
          stockData: [], // 表格数据
          loading: true, // 加载状态
          currentPage: 1, // 当前页码
          pageSize: 10, // 每页显示条数
      };
  },
  computed: {
      // 计算当前页的数据
      paginatedStockList() {
          const start = (this.currentPage - 1) * this.pageSize;
          const end = start + this.pageSize;
          return this.stockData.slice(start, end);
      },
  },
  methods: {
      async fetchStockData() {
          this.loading = true; // 显示加载动画
          try {
              const response = await fetch('http://localhost:5000/api/settings/newStock_Calendar'); // 替换为你的 Flask API 地址
              if (!response.ok) {
                  throw new Error(`HTTP error! status: ${response.status}`);
              }
              const data = await response.json();
              this.stockData = data; // 将返回的数据赋值给 stockData
              console.log('Fetched Data:', data); // 调试输出数据
          } catch (error) {
              console.error('获取数据失败:', error);
              this.stockData = []; // 如果请求失败，清空数据
          } finally {
              this.loading = false; // 数据加载完成后关闭加载动画
          }
      },
           // 日期格式化方法
           formatDate(dateValue) {
            if (!dateValue) return ''; // 如果日期为空，返回空字符串
  
            // 判断是否为时间戳
            if (typeof dateValue === 'number') {
                dateValue = new Date(dateValue); // 将时间戳转换为 Date 对象
            }
  
            // 判断是否为 ISO 字符串
            if (typeof dateValue === 'string') {
                dateValue = new Date(dateValue); // 将 ISO 字符串转换为 Date 对象
            }
  
            // 格式化日期为 YYYY-MM-DD
            const year = dateValue.getFullYear();
            const month = String(dateValue.getMonth() + 1).padStart(2, '0'); // 月份从 0 开始
            const day = String(dateValue.getDate()).padStart(2, '0');
  
            return `${year}-${month}-${day}`;
        },
      handlePageChange(page) {
          this.currentPage = page; // 更新当前页码
      },
      cellStyle({ row, column, rowIndex, columnIndex }) {
          const prop = column.property; 
          // 默认返回空对象（不改变样式）
          return {};
      },
  },
  mounted() {
      this.fetchStockData(); // 页面加载时自动获取数据
  },
});

  // 新股上会6
  new Vue({
    el: '#tab6',
    data() {
        return {
            stockData: [], // 表格数据
            loading: true, // 加载状态
            currentPage: 1, // 当前页码
            pageSize: 10, // 每页显示条数
        };
    },
    computed: {
        // 计算当前页的数据
        paginatedStockList() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.stockData.slice(start, end);
        },
    },
    methods: {
        async fetchStockData() {
            this.loading = true; // 显示加载动画
            try {
                const response = await fetch('http://localhost:5000/api/settings/newstock_meeting'); // 替换为你的 Flask API 地址
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                const data = await response.json();
                this.stockData = data; // 将返回的数据赋值给 stockData
                console.log('Fetched Data:', data); // 调试输出数据
            } catch (error) {
                console.error('获取数据失败:', error);
                this.stockData = []; // 如果请求失败，清空数据
            } finally {
                this.loading = false; // 数据加载完成后关闭加载动画
            }
        },
        handlePageChange(page) {
            this.currentPage = page; // 更新当前页码
        },
    
        cellStyle({ row, column, rowIndex, columnIndex }) {
            const prop = column.property;

            // 判断是否需要应用颜色规则
            if (
                ['latestPrice', 'todayMainForceRatio', 'todayPriceChange', 
                 'fiveDayMainForceRatio', 'fiveDayPriceChange', 
                 'tenDayMainForceRatio', 'tenDayPriceChange'].includes(prop)
            ) {
                const value = parseFloat(row[prop]);
                if (value > 0) {
                    return { color: 'red' }; // 大于零为红色
                } else if (value < 0) {
                    return { color: 'green' }; // 小于零为绿色
                }
            }

            // 默认返回空对象（不改变样式）
            return {};
        },
        formatToTwoDecimals(row, column, cellValue) {
            if (typeof cellValue === 'number') {
                return cellValue.toFixed(2); // 保留两位小数
            }
            return cellValue; // 如果不是数字，直接返回原值
        },
       // 格式化函数：将数值转换为百分数，并保留两位小数（今日涨跌幅）
       formatToPercentage(row, column, cellValue) {
        let value = parseFloat(cellValue); // 将字符串转换为数值
        if (!isNaN(value)) {
            const percentageValue = (value * 100).toFixed(2); // 转换为百分数并保留两位小数
            return `${percentageValue}%`;
        }
        return cellValue; // 如果无法转换为数值，直接返回原值
    },
    },
    mounted() {
        this.fetchStockData(); // 页面加载时自动获取数据
    },
});






  