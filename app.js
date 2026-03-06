// 全局变量
let employees = [];
let charts = {};

// 颜色配置
const colors = [
    '#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b',
    '#fa709a', '#fee140', '#30cfd0', '#a8edea', '#fed6e3',
    '#c471f5', '#12c2e9', '#f6d365', '#fda085', '#96e6a1'
];

// 解析CSV数据
function parseCSV(csvText) {
    const lines = csvText.trim().split('\n');
    const headers = lines[0].split(',');
    const data = [];

    for (let i = 1; i < lines.length; i++) {
        if (!lines[i].trim()) continue;
        const values = lines[i].split(',');
        const employee = {
            name: values[0],
            department: values[1],
            position: values[2],
            salary: parseInt(values[3]),
            hireDate: values[4]
        };
        data.push(employee);
    }
    return data;
}

// 计算工龄
function calculateTenure(hireDate) {
    const hire = new Date(hireDate);
    const now = new Date();
    const diffTime = Math.abs(now - hire);
    const diffYears = diffTime / (1000 * 60 * 60 * 24 * 365);
    return diffYears.toFixed(1);
}

// 更新统计卡片
function updateStatsCards() {
    document.getElementById('totalEmployees').textContent = employees.length;

    const avgSalary = employees.reduce((sum, emp) => sum + emp.salary, 0) / employees.length;
    document.getElementById('avgSalary').textContent = '¥' + Math.round(avgSalary).toLocaleString();

    const departments = [...new Set(employees.map(emp => emp.department))];
    document.getElementById('totalDepts').textContent = departments.length;

    const avgTenure = employees.reduce((sum, emp) => sum + parseFloat(calculateTenure(emp.hireDate)), 0) / employees.length;
    document.getElementById('avgTenure').textContent = avgTenure.toFixed(1);
}

// 创建部门人数图表
function createDepartmentChart() {
    const deptCount = {};
    employees.forEach(emp => {
        deptCount[emp.department] = (deptCount[emp.department] || 0) + 1;
    });

    const ctx = document.getElementById('departmentChart').getContext('2d');
    charts.department = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(deptCount),
            datasets: [{
                data: Object.values(deptCount),
                backgroundColor: colors
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'right'
                }
            }
        }
    });
}

// 创建部门平均工资图表
function createSalaryChart() {
    const deptSalary = {};
    const deptCount = {};

    employees.forEach(emp => {
        deptSalary[emp.department] = (deptSalary[emp.department] || 0) + emp.salary;
        deptCount[emp.department] = (deptCount[emp.department] || 0) + 1;
    });

    const avgSalary = {};
    Object.keys(deptSalary).forEach(dept => {
        avgSalary[dept] = Math.round(deptSalary[dept] / deptCount[dept]);
    });

    const ctx = document.getElementById('salaryChart').getContext('2d');
    charts.salary = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(avgSalary),
            datasets: [{
                label: '平均工资',
                data: Object.values(avgSalary),
                backgroundColor: colors,
                borderRadius: 5
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '¥' + value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}

// 创建职位分布图表
function createPositionChart() {
    const positionCount = {};
    employees.forEach(emp => {
        positionCount[emp.position] = (positionCount[emp.position] || 0) + 1;
    });

    const sortedPositions = Object.entries(positionCount)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10);

    const ctx = document.getElementById('positionChart').getContext('2d');
    charts.position = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: sortedPositions.map(p => p[0]),
            datasets: [{
                data: sortedPositions.map(p => p[1]),
                backgroundColor: colors
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'right'
                }
            }
        }
    });
}

// 创建工资区间图表
function createSalaryRangeChart() {
    const ranges = {
        '0-8K': 0,
        '8K-12K': 0,
        '12K-16K': 0,
        '16K-20K': 0,
        '20K+': 0
    };

    employees.forEach(emp => {
        if (emp.salary < 8000) ranges['0-8K']++;
        else if (emp.salary < 12000) ranges['8K-12K']++;
        else if (emp.salary < 16000) ranges['12K-16K']++;
        else if (emp.salary < 20000) ranges['16K-20K']++;
        else ranges['20K+']++;
    });

    const ctx = document.getElementById('salaryRangeChart').getContext('2d');
    charts.salaryRange = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(ranges),
            datasets: [{
                label: '人数',
                data: Object.values(ranges),
                backgroundColor: colors,
                borderRadius: 5
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// 创建入职趋势图表
function createHireTrendChart() {
    const yearCount = {};
    employees.forEach(emp => {
        const year = new Date(emp.hireDate).getFullYear();
        yearCount[year] = (yearCount[year] || 0) + 1;
    });

    const sortedYears = Object.keys(yearCount).sort();

    const ctx = document.getElementById('hireTrendChart').getContext('2d');
    charts.hireTrend = new Chart(ctx, {
        type: 'line',
        data: {
            labels: sortedYears,
            datasets: [{
                label: '入职人数',
                data: sortedYears.map(year => yearCount[year]),
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 5
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// 填充部门筛选下拉框
function populateDeptFilter() {
    const deptFilter = document.getElementById('deptFilter');
    const departments = [...new Set(employees.map(emp => emp.department))].sort();

    departments.forEach(dept => {
        const option = document.createElement('option');
        option.value = dept;
        option.textContent = dept;
        deptFilter.appendChild(option);
    });
}

// 渲染员工表格
function renderEmployeeTable(filterDept = '', searchTerm = '') {
    const tbody = document.getElementById('employeeTable');
    tbody.innerHTML = '';

    const filteredEmployees = employees.filter(emp => {
        const matchDept = !filterDept || emp.department === filterDept;
        const matchSearch = !searchTerm || emp.name.includes(searchTerm);
        return matchDept && matchSearch;
    });

    filteredEmployees.forEach(emp => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${emp.name}</td>
            <td>${emp.department}</td>
            <td>${emp.position}</td>
            <td>¥${emp.salary.toLocaleString()}</td>
            <td>${emp.hireDate}</td>
            <td>${calculateTenure(emp.hireDate)}</td>
        `;
        tbody.appendChild(row);
    });

    if (filteredEmployees.length === 0) {
        const row = document.createElement('tr');
        row.innerHTML = '<td colspan="6" style="text-align: center; color: #888;">暂无数据</td>';
        tbody.appendChild(row);
    }
}

// 初始化筛选和搜索功能
function initFilters() {
    const deptFilter = document.getElementById('deptFilter');
    const searchInput = document.getElementById('searchInput');

    deptFilter.addEventListener('change', () => {
        renderEmployeeTable(deptFilter.value, searchInput.value);
    });

    searchInput.addEventListener('input', () => {
        renderEmployeeTable(deptFilter.value, searchInput.value);
    });
}

// 初始化应用
async function init() {
    try {
        // 从CSV文件读取数据
        const response = await fetch('employees.csv');
        const csvText = await response.text();
        employees = parseCSV(csvText);

        updateStatsCards();
        createDepartmentChart();
        createSalaryChart();
        createPositionChart();
        createSalaryRangeChart();
        createHireTrendChart();
        populateDeptFilter();
        renderEmployeeTable();
        initFilters();

    } catch (error) {
        console.error('加载数据失败:', error);
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', init);
