// 自定义提示框样式类名（避免样式冲突）
const TOOLTIP_CLASS = 'custom-chart-tooltip-' + Math.random().toString(36).substr(2, 9);

// 在文档头部插入独立的样式
const styleElement = document.createElement('style');
styleElement.textContent = `
.${TOOLTIP_CLASS} {
    position: absolute;
    display: block;
    white-space: nowrap;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    pointer-events: none;
    padding: 0;
    z-index: 9999;
    border: none;
    margin: 0;
    background: none;
    transform: scale(0.75);
}

.${TOOLTIP_CLASS}-content {
    position: relative;
    display: inline-block;
    border-radius: 3px;
    background: linear-gradient(145deg, rgba(40, 44, 52, 0.98), rgba(30, 34, 42, 0.98));
    backdrop-filter: blur(10px);
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.15);
    padding: 0;
    margin: 0;
    overflow: hidden;
    min-width: 100px;
    max-width: 140px;
}

.${TOOLTIP_CLASS}-header {
    padding: 3px 6px;
    background: rgba(255, 255, 255, 0.05);
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    font-size: 10px;
    font-weight: 500;
    color: rgba(255, 255, 255, 0.95);
    line-height: 1.1;
}

.${TOOLTIP_CLASS}-body {
    padding: 3px 6px;
}

.${TOOLTIP_CLASS}-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1px 0;
    line-height: 1.1;
}

.${TOOLTIP_CLASS}-label {
    color: rgba(255, 255, 255, 0.6);
    font-size: 9px;
    margin-right: 6px;
}

.${TOOLTIP_CLASS}-value {
    font-size: 10px;
    font-weight: 500;
    font-variant-numeric: tabular-nums;
}

.${TOOLTIP_CLASS}-footer {
    margin-top: 2px;
    padding-top: 2px;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    font-size: 8px;
    color: rgba(255, 255, 255, 0.5);
    text-align: center;
    line-height: 1.1;
}

.${TOOLTIP_CLASS}-arrow {
    position: absolute;
    width: 0;
    height: 0;
    border-style: solid;
    border-width: 3px;
    border-color: transparent;
}

.${TOOLTIP_CLASS}-arrow-top {
    bottom: 100%;
    left: 50%;
    transform: translateX(-50%);
    border-bottom-color: rgba(40, 44, 52, 0.98);
}

.${TOOLTIP_CLASS}-arrow-bottom {
    top: 100%;
    left: 50%;
    transform: translateX(-50%);
    border-top-color: rgba(40, 44, 52, 0.98);
}
`;
document.head.appendChild(styleElement);

// 初始化所有图表
async function initCharts() {
    // 如果不是在涨停页面，直接返回
    if (!document.getElementById('stock').classList.contains('active')) {
        return;
    }

    try {
        // 直接使用第一个股票的代码初始化图表
        const defaultStockCode = '600519'; // 默认使用贵州茅台的股票代码
        
        // 初始化所有图表
        initRevenueChart(defaultStockCode);
        initProfitChart(defaultStockCode);
        initTechBreakthroughChart(defaultStockCode);
        initRiskWarningChart(defaultStockCode);
    } catch (error) {
        console.error('初始化图表失败:', error);
    }
}

// 更新所有图表
async function updateAllCharts(stockCode) {
    try {
        // 更新图表
        initRevenueChart(stockCode);
        initProfitChart(stockCode);
        initTechBreakthroughChart(stockCode);
        initRiskWarningChart(stockCode);
    } catch (error) {
        console.error('更新图表失败:', error);
    }
}

// 基础图表配置
const baseChartConfig = {
    backgroundColor: 'transparent',
    grid: {
        top: '30px',
        left: '30px',
        right: '30px',
        bottom: '20px',
        containLabel: true
    },
    legend: {
        top: '10px',
        textStyle: {
            fontSize: 12,
            color: '#666'
        }
    },
    tooltip: {
        trigger: 'axis',
        position: 'top',
        backgroundColor: 'rgba(0, 0, 0, 0.85)',
        borderWidth: 0,
        padding: [3, 8],
        textStyle: {
            fontSize: 18,
            color: '#fff',
            lineHeight: 1
        },
        extraCssText: `
            width: fit-content !important; 
            height: fit-content !important;
            box-shadow: 0 3px 12px rgba(0,0,0,0.2);
            border-radius: 6px;
            backdrop-filter: blur(8px);
        `,
        axisPointer: {
            type: 'line',
            lineStyle: {
                color: 'rgba(255, 255, 255, 0.25)',
                width: 1
            }
        },
        formatter: function(params) {
            return `<div style="white-space:nowrap">
                <div style="font-size:18px;font-weight:500;color:#fff;line-height:1;padding:3px 0">${params[0].axisValue}</div>
                ${params.map(param => `
                    <div style="display:flex;align-items:center;padding:3px 0">
                        <span style="color:rgba(255,255,255,0.7);font-size:18px;margin-right:16px">${param.seriesName}</span>
                        <span style="color:${param.color};font-size:18px;font-weight:500">${param.value}${param.seriesIndex === 1 ? '%' : '亿'}</span>
                    </div>
                `).join('')}</div>`;
        }
    }
};

// 获取最近4年的年份数组
function getRecentYears() {
    const currentYear = new Date().getFullYear();
    return [
        currentYear - 3 + '年',
        currentYear - 2 + '年', 
        currentYear - 1 + '年',
        currentYear + '年'
    ];
}

// 营收增长趋势图
function initRevenueChart(stockCode) {
    const revenueChart = echarts.init(document.getElementById('revenueChart'));
    const data = getChartData(stockCode);
    
    // 添加调试信息
    console.log('年份数据:', getRecentYears());
    
    // 计算同比增长率
    const growthRates = [];
    for (let i = 1; i < data.revenue.length; i++) {
        const growth = ((data.revenue[i] - data.revenue[i-1]) / data.revenue[i-1] * 100).toFixed(2);
        growthRates.push(parseFloat(growth));
    }
    growthRates.unshift(0);

    const option = {
        ...baseChartConfig,
        xAxis: {
            type: 'category',
            data: getRecentYears(),
            axisLabel: {
                fontSize: 11
            }
        },
        yAxis: [
            {
                type: 'value',
                name: '营收(亿元)',
                position: 'left',
                axisLabel: {
                    fontSize: 11
                }
            },
            {
                type: 'value',
                name: '增长率(%)',
                position: 'right',
                axisLabel: {
                    formatter: '{value}%'
                }
            }
        ],
        series: [
            {
                name: '营收',
                type: 'bar',
                data: data.revenue,
                itemStyle: {
                    color: '#1a73e8'
                }
            },
            {
                name: '同比增长',
                type: 'line',
                yAxisIndex: 1,
                data: growthRates,
                itemStyle: {
                    color: '#34a853'
                }
            }
        ],
        tooltip: {
            ...baseChartConfig.tooltip,
            className: TOOLTIP_CLASS,
            formatter: function(params) {
                return `<div style="white-space:nowrap">
                    <div style="font-size:18px;font-weight:500;color:#fff;line-height:1;padding:3px 0">${params[0].axisValue}</div>
                    <div style="display:flex;align-items:center;padding:3px 0">
                        <span style="color:rgba(255,255,255,0.6);font-size:18px;margin-right:16px">营收</span>
                        <span style="color:#1a73e8;font-size:18px;font-weight:500">${params[0].data}亿</span>
                    </div>
                    <div style="display:flex;align-items:center;padding:3px 0">
                        <span style="color:rgba(255,255,255,0.6);font-size:18px;margin-right:16px">同比增长</span>
                        <span style="color:#34a853;font-size:18px;font-weight:500">${params[1].data}%</span>
                    </div></div>`;
            }
        }
    };
    
    revenueChart.setOption(option);
    return revenueChart;
}

// 利润增长趋势图
function initProfitChart(stockCode) {
    const profitChart = echarts.init(document.getElementById('profitChart'));
    const data = getChartData(stockCode);
    
    // 计算同比增长率
    const growthRates = [];
    for (let i = 1; i < data.profit.length; i++) {
        const growth = ((data.profit[i] - data.profit[i-1]) / data.profit[i-1] * 100).toFixed(2);
        growthRates.push(parseFloat(growth));
    }
    growthRates.unshift(0);

    const option = {
        ...baseChartConfig,
        xAxis: {
            type: 'category',
            data: getRecentYears(),
            axisLabel: {
                fontSize: 11
            }
        },
        yAxis: [
            {
                type: 'value',
                name: '净利润(亿元)',
                position: 'left',
                axisLabel: {
                    fontSize: 11
                }
            },
            {
                type: 'value',
                name: '增长率(%)',
                position: 'right',
                axisLabel: {
                    formatter: '{value}%'
                }
            }
        ],
        series: [
            {
                name: '净利润',
                type: 'bar',
                data: data.profit,
                itemStyle: {
                    color: '#ea4335'
                }
            },
            {
                name: '同比增长',
                type: 'line',
                yAxisIndex: 1,
                data: growthRates,
                itemStyle: {
                    color: '#fbbc05'
                }
            }
        ],
        tooltip: {
            ...baseChartConfig.tooltip,
            className: TOOLTIP_CLASS,
            formatter: function(params) {
                return `<div style="white-space:nowrap">
                    <div style="font-size:18px;font-weight:500;color:#fff;line-height:1;padding:3px 0">${params[0].axisValue}</div>
                    <div style="display:flex;align-items:center;padding:3px 0">
                        <span style="color:rgba(255,255,255,0.6);font-size:18px;margin-right:16px">净利润</span>
                        <span style="color:#ea4335;font-size:18px;font-weight:500">${params[0].data}亿</span>
                    </div>
                    <div style="display:flex;align-items:center;padding:3px 0">
                        <span style="color:rgba(255,255,255,0.6);font-size:18px;margin-right:16px">同比增长</span>
                        <span style="color:#fbbc05;font-size:18px;font-weight:500">${params[1].data}%</span>
                    </div></div>`;
            }
        }
    };
    
    profitChart.setOption(option);
    return profitChart;
}

// 技术创新指标图（雷达图）
function initTechBreakthroughChart(stockCode) {
    const techChart = echarts.init(document.getElementById('techBreakthroughChart'));
    const data = getChartData(stockCode);
    
    const option = {
        backgroundColor: 'transparent',
        radar: {
            center: ['50%', '55%'],
            radius: '65%',
            splitNumber: 4,
            axisName: {
                color: '#666',
                fontSize: 12
            },
            splitLine: {
                lineStyle: {
                    color: 'rgba(0,0,0,0.1)'
                }
            },
            splitArea: {
                show: true,
                areaStyle: {
                    color: ['rgba(255,255,255,0.5)', 'rgba(248,249,250,0.5)']
                }
            },
            indicator: [
                { name: '专利数量', max: 100 },
                { name: '研发投入', max: 100 },
                { name: '技术突破', max: 100 },
                { name: '产品创新', max: 100 },
                { name: '市场认可度', max: 100 }
            ]
        },
        series: [{
            type: 'radar',
            data: [{
                value: Object.values(data.techInnovation),
                name: '技术创新',
                areaStyle: {
                    color: 'rgba(26,115,232,0.2)'
                },
                lineStyle: {
                    color: '#1a73e8',
                    width: 2
                },
                itemStyle: {
                    color: '#1a73e8'
                }
            }]
        }],
        tooltip: {
            trigger: 'item',
            position: function (point, params, dom, rect, size) {
                // 获取图表容器的尺寸
                const viewWidth = size.viewSize[0];
                const viewHeight = size.viewSize[1];
                // 获取提示框的尺寸
                const tooltipWidth = dom.offsetWidth;
                const tooltipHeight = dom.offsetHeight;
                // 获取鼠标位置
                const x = point[0];
                const y = point[1];
                
                // 计算最佳位置
                let posX = x + 15;  // 默认在鼠标右侧
                let posY = y + 15;  // 默认在鼠标下方
                
                // 如果右侧空间不足，显示在左侧
                if (x + tooltipWidth + 15 > viewWidth) {
                    posX = x - tooltipWidth - 15;
                }
                
                // 如果下方空间不足，显示在上方
                if (y + tooltipHeight + 15 > viewHeight) {
                    posY = y - tooltipHeight - 15;
                }
                
                return [posX, posY];
            },
            backgroundColor: 'rgba(0, 0, 0, 0.85)',
            borderWidth: 0,
            padding: [3, 8],
            textStyle: {
                fontSize: 18,
                color: '#fff',
                lineHeight: 1
            },
            extraCssText: `
                width: fit-content !important; 
                height: fit-content !important;
                box-shadow: 0 3px 12px rgba(0,0,0,0.2);
                border-radius: 6px;
                backdrop-filter: blur(8px);
            `,
            formatter: function(params) {
                const indicators = {
                    '专利数量': params.value[0],
                    '研发投入': params.value[1],
                    '技术突破': params.value[2],
                    '产品创新': params.value[3],
                    '市场认可度': params.value[4]
                };
                
                return `<div style="white-space:nowrap">
                    <div style="font-size:18px;font-weight:500;color:#fff;line-height:1;padding:3px 0">技术创新评分</div>
                    ${Object.entries(indicators).map(([name, value]) => `
                        <div style="display:flex;align-items:center;padding:3px 0">
                            <span style="color:rgba(255,255,255,0.7);font-size:18px;margin-right:16px">${name}</span>
                            <span style="color:#1a73e8;font-size:18px;font-weight:500">${value}%</span>
                        </div>
                    `).join('')}</div>`;
            }
        }
    };
    
    techChart.setOption(option);
    return techChart;
}

// 风险预警图（饼图）
function initRiskWarningChart(stockCode) {
    const riskChart = echarts.init(document.getElementById('riskWarningChart'));
    const data = getChartData(stockCode);
    
    const option = {
        backgroundColor: 'transparent',
        legend: {
            orient: 'vertical',
            right: '10%',
            top: 'center',
            textStyle: {
                fontSize: 12,
                color: '#666'
            }
        },
        series: [{
            name: '风险占比',
            type: 'pie',
            radius: ['40%', '70%'],
            center: ['35%', '50%'],
            avoidLabelOverlap: true,
            label: {
                show: true,
                position: 'outside',
                formatter: '{b}\n{c}%',
                color: '#666',
                fontSize: 12
            },
            labelLine: {
                length: 15,
                length2: 10,
                smooth: true
            },
            data: data.riskWarning.map(item => ({
                ...item,
                itemStyle: {
                    color: item.name === '经营风险' ? '#1a73e8' :
                           item.name === '财务风险' ? '#34a853' :
                           item.name === '行业风险' ? '#fbbc05' :
                           '#ea4335'
                }
            }))
        }],
        tooltip: {
            trigger: 'item',
            position: 'top',
            backgroundColor: 'rgba(0, 0, 0, 0.85)',
            borderWidth: 0,
            padding: [3, 8],
            textStyle: {
                fontSize: 18,
                color: '#fff',
                lineHeight: 1
            },
            extraCssText: `
                width: fit-content !important; 
                height: fit-content !important;
                box-shadow: 0 3px 12px rgba(0,0,0,0.2);
                border-radius: 6px;
                backdrop-filter: blur(8px);
            `,
            formatter: function(params) {
                const colors = {
                    '经营风险': '#1a73e8',
                    '财务风险': '#34a853',
                    '行业风险': '#fbbc05',
                    '技术风险': '#ea4335'
                };
                return `<div style="white-space:nowrap">
                    <div style="font-size:18px;font-weight:500;color:#fff;line-height:1;padding:3px 0">${params.name}</div>
                    <div style="display:flex;align-items:center;padding:3px 0">
                        <span style="color:rgba(255,255,255,0.7);font-size:18px;margin-right:16px">占比</span>
                        <span style="color:${colors[params.name]};font-size:18px;font-weight:500">${params.value}%</span>
                    </div></div>`;
            }
        }
    };
    
    riskChart.setOption(option);
    return riskChart;
}

// 图表自适应函数优化
function resizeChart(chart) {
    if (!chart) return;
    
    const container = chart.getDom().parentElement;
    if (!container) return;
    
    const rect = container.getBoundingClientRect();
    if (rect.width > 0 && rect.height > 0) {
        chart.resize({
            width: rect.width,
            height: rect.height
        });
    }
}

// 添加防抖函数
function debounce(fn, delay = 100) {
    let timer = null;
    return function(...args) {
        if (timer) clearTimeout(timer);
        timer = setTimeout(() => fn.apply(this, args), delay);
    };
}

// 优化窗口大小变化监听
window.addEventListener('resize', debounce(() => {
    document.querySelectorAll('.chart').forEach(container => {
        const chart = echarts.getInstanceByDom(container);
        if (chart) {
            resizeChart(chart);
        }
    });
}));

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
}); 