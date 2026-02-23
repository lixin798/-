class ChartManager {
    constructor() {
        this.charts = {};
        // 等待DOM加载完成后再初始化Vue
        document.addEventListener('DOMContentLoaded', () => {
            this.initVue();
            this.initCharts();
        });
    }

    // 初始化Vue实例
    initVue() {
        this.vue = new Vue({
            el: '#analysisSection',
            data: {
                selectedStock: '',
                followedStocks: []
            },
            mounted() {
                console.log('Vue mounted');
                this.loadFollowedStocks();
            },
            methods: {
                // 加载关注的股票列表
                async loadFollowedStocks() {
                    try {
                        const response = await API.getUserStocks();
                        if (!response || !Array.isArray(response)) {
                            throw new Error('Invalid response format');
                        }
                        return response;
                    } catch (error) {
                        console.error('Failed to load followed stocks:', error);
                        this.$message.error('加载关注股票失败，请稍后重试');
                        return [];
                    }
                },

                // 处理股票切换
                async handleStockChange(value) {
                    await this.updateAllCharts(value);
                },

                // 更新所有图表
                async updateAllCharts(stockCode) {
                    if (!stockCode) return;

                    try {
                        console.log('Updating charts for stock:', stockCode);

                        // 更新营收和利润图表
                        const revenueResponse = await fetch(`http://localhost:5000/api/stocks/${stockCode}/revenue`);
                        const revenueData = await revenueResponse.json();
                        console.log('Revenue data:', revenueData);

                        // 初始化图表实例
                        const charts = {
                            revenueChart: echarts.init(document.getElementById('revenueChart')),
                            profitChart: echarts.init(document.getElementById('profitChart')),
                            techChart: echarts.init(document.getElementById('techBreakthroughChart')),
                            riskChart: echarts.init(document.getElementById('riskWarningChart'))
                        };

                        // 检查图表容器尺寸
                        Object.entries(charts).forEach(([name, chart]) => {
                            const container = chart.getDom();
                            console.log(`${name} container size:`, {
                                width: container.clientWidth,
                                height: container.clientHeight
                            });
                        });

                        // 更新通用提示框配置
                        const commonTooltipConfig = {
                            confine: true,
                            backgroundColor: 'rgba(255, 255, 255, 0.95)',
                            borderColor: 'rgba(0, 0, 0, 0.05)',
                            borderWidth: 1,
                            padding: [6, 8],
                            textStyle: {
                                color: '#333',
                                fontSize: '12px',
                                lineHeight: 1.2
                            },
                            position: function (point, params, dom, rect, size) {
                                // 获取图表容器的尺寸
                                const chartWidth = size.viewSize[0];
                                const chartHeight = size.viewSize[1];
                                // 提示框的尺寸
                                const tooltipWidth = size.contentSize[0];
                                const tooltipHeight = size.contentSize[1];
                                // 鼠标位置
                                const x = point[0];
                                const y = point[1];

                                // 计算最佳显示位置
                                let posX = x + 10;
                                let posY = y + 10;

                                // 如果右侧空间不足，显示在左侧
                                if (x + tooltipWidth + 10 > chartWidth) {
                                    posX = x - tooltipWidth - 10;
                                }

                                // 如果下方空间不足，显示在上方
                                if (y + tooltipHeight + 10 > chartHeight) {
                                    posY = y - tooltipHeight - 10;
                                }

                                return [posX, posY];
                            },
                            extraCssText: `
                                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
                                border-radius: 4px;
                                backdrop-filter: blur(4px);
                                min-width: auto;
                                max-width: 180px;
                                height: auto;
                            `,
                            formatter: function (params) {
                                if (Array.isArray(params)) {
                                    const year = params[0].name;
                                    const value = params[0].value;
                                    const growth = params[1] ? params[1].value : 0;

                                    return `<div style="font-size:12px;line-height:1.2">
                                        <div style="margin-bottom:2px">${year}年</div>
                                        <div style="display:flex;justify-content:space-between;align-items:center;margin:2px 0">
                                            <span style="color:#666">${params[0].seriesName}</span>
                                            <span style="font-weight:500">${value}</span>
                                        </div>
                                        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:2px">
                                            <span style="color:#666">同比增长</span>
                                            <span style="color:${growth >= 0 ? '#34a853' : '#ea4335'}">${growth}%</span>
                                        </div>
                                    </div>`;
                                } else {
                                    return `<div style="font-size:12px;line-height:1.2">
                                        <div style="margin-bottom:2px">${params.name}</div>
                                        <div style="display:flex;justify-content:space-between;align-items:center">
                                            <span style="color:#666">得分</span>
                                            <span style="font-weight:500">${params.value}</span>
                                        </div>
                                    </div>`;
                                }
                            }
                        };

                        // 修改营收图表配置
                        charts.revenueChart.setOption({
                            title: {
                                text: '营收增长趋势',
                                left: 'center'
                            },
                            tooltip: {
                                ...commonTooltipConfig,
                                trigger: 'axis',
                                axisPointer: {
                                    type: 'shadow',
                                    shadowStyle: {
                                        color: 'rgba(0,0,0,0.02)',
                                        opacity: 0.8
                                    }
                                }
                            },
                            legend: {
                                data: ['营收(亿)', '同比增长(%)'],
                                top: 25
                            },
                            grid: {
                                left: '3%',
                                right: '4%',
                                bottom: '3%',
                                containLabel: true
                            },
                            xAxis: {
                                type: 'category',
                                data: ['2020', '2021', '2022', '2023', '2024']
                            },
                            yAxis: [{
                                type: 'value',
                                name: '营收(亿)',
                                position: 'left'
                            }, {
                                type: 'value',
                                name: '同比增长(%)',
                                position: 'right',
                                axisLabel: { formatter: '{value}%' }
                            }],
                            series: [{
                                name: '营收(亿)',
                                type: 'bar',
                                data: revenueData.revenue,
                                itemStyle: { color: '#1a73e8' }
                            }, {
                                name: '同比增长(%)',
                                type: 'line',
                                yAxisIndex: 1,
                                data: this.calculateGrowth(revenueData.revenue),
                                itemStyle: { color: '#34a853' }
                            }]
                        });

                        // 修改利润图表配置
                        charts.profitChart.setOption({
                            title: {
                                text: '利润增长趋势',
                                left: 'center'
                            },
                            tooltip: {
                                ...commonTooltipConfig,
                                trigger: 'axis',
                                axisPointer: {
                                    type: 'shadow',
                                    shadowStyle: {
                                        color: 'rgba(0,0,0,0.02)',
                                        opacity: 0.8
                                    }
                                }
                            },
                            legend: {
                                data: ['利润(亿)', '同比增长(%)'],
                                top: 25
                            },
                            grid: {
                                left: '3%',
                                right: '4%',
                                bottom: '3%',
                                containLabel: true
                            },
                            xAxis: {
                                type: 'category',
                                data: ['2020', '2021', '2022', '2023', '2024']
                            },
                            yAxis: [{
                                type: 'value',
                                name: '利润(亿)',
                                position: 'left'
                            }, {
                                type: 'value',
                                name: '同比增长(%)',
                                position: 'right',
                                axisLabel: { formatter: '{value}%' }
                            }],
                            series: [{
                                name: '利润(亿)',
                                type: 'bar',
                                data: revenueData.profit,
                                itemStyle: { color: '#ea4335' }
                            }, {
                                name: '同比增长(%)',
                                type: 'line',
                                yAxisIndex: 1,
                                data: this.calculateGrowth(revenueData.profit),
                                itemStyle: { color: '#fbbc05' }
                            }]
                        });

                        // 修改技术创新图表配置
                        const techResponse = await fetch(`http://localhost:5000/api/stocks/${stockCode}/tech-innovation`);
                        const techData = await techResponse.json();
                        charts.techChart.setOption({
                            title: {
                                text: '技术创新指标',
                                left: 'center'
                            },
                            tooltip: {
                                ...commonTooltipConfig,
                                trigger: 'item',
                                formatter: function (params) {
                                    return `${params.name}<br/>
                                            得分：${params.value}`;
                                }
                            },
                            radar: {
                                indicator: techData.indicators.map(item => ({
                                    name: item.name,
                                    max: 100
                                })),
                                center: ['50%', '55%'],
                                radius: '65%'
                            },
                            series: [{
                                type: 'radar',
                                data: [{
                                    value: techData.indicators.map(item => item.value),
                                    name: '技术评分',
                                    areaStyle: {
                                        color: 'rgba(26,115,232,0.2)'
                                    },
                                    lineStyle: {
                                        color: '#1a73e8'
                                    }
                                }]
                            }]
                        });

                        // 修改风险预警图表配置
                        const riskResponse = await fetch(`http://localhost:5000/api/stocks/${stockCode}/risk-warning`);
                        const riskData = await riskResponse.json();
                        charts.riskChart.setOption({
                            title: {
                                text: '风险预警分析',
                                left: 'center'
                            },
                            tooltip: {
                                ...commonTooltipConfig,
                                trigger: 'item',
                                formatter: function (params) {
                                    return `${params.name}<br/>
                                            风险值：${params.value}%`;
                                }
                            },
                            series: [{
                                type: 'pie',
                                radius: '60%',
                                center: ['50%', '55%'],
                                data: riskData.risks.map(item => ({
                                    name: item.name,
                                    value: item.value,
                                    itemStyle: {
                                        color: item.name === '经营风险' ? '#1a73e8' :
                                            item.name === '财务风险' ? '#34a853' :
                                                item.name === '行业风险' ? '#fbbc05' : '#ea4335'
                                    }
                                })),
                                label: {
                                    formatter: '{b}: {c}%'
                                }
                            }]
                        });

                    } catch (error) {
                        console.error('Failed to update charts:', error);
                    }
                },

                // 计算同比增长率
                calculateGrowth(data) {
                    const growth = [];
                    for (let i = 1; i < data.length; i++) {
                        const rate = ((data[i] - data[i - 1]) / data[i - 1] * 100).toFixed(2);
                        growth.push(parseFloat(rate));
                    }
                    growth.unshift(0); // 第一年增长率为0
                    return growth;
                }
            }
        });
    }

    // 初始化图表
    initCharts() {
        console.log('Initializing charts...');
        const chartIds = ['revenueChart', 'profitChart', 'techBreakthroughChart', 'riskWarningChart'];

        chartIds.forEach(id => {
            const el = document.getElementById(id);
            if (el) {
                console.log(`Initializing chart: ${id}`);
                this.charts[id] = echarts.init(el);
            } else {
                console.error(`Element not found: ${id}`);
            }
        });

        // 添加窗口大小变化监听
        window.addEventListener('resize', () => {
            Object.values(this.charts).forEach(chart => {
                if (chart) {
                    chart.resize();
                }
            });
        });
    }
}

// 创建单个实例
const chartManager = new ChartManager(); 