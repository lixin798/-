new Vue({
    el: '#settingsApp',
    data() {
        return {
            stockForm: {
                code: '',
                name: ''
            },
            editDialogVisible: false,
            editingStock: {
                code: '',
                name: '',
                index: -1
            },
            rules: {
                code: [
                    { required: true, message: '请输入股票代码', trigger: 'blur' },
                    { pattern: /^\d{6}$/, message: '股票代码必须是6位数字', trigger: 'blur' }
                ],
                name: [
                    { required: true, message: '请输入股票名称', trigger: 'blur' }
                ]
            },
            stockList: [],
            loading: false,
            currentPage: 1,
            pageSize: 10,
            total: 0
        }
    },
    computed: {
        // 计算当前页的数据
        paginatedStockList() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.stockList.slice(start, end);
        }
    },
    methods: {
        // 获取股票列表
        async fetchStockList() {
            try {
                this.loading = true;
                const response = await fetch('http://localhost:5000/api/settings/stocks');
                if (!response.ok) {
                    throw new Error('获取股票列表失败');
                }
                const data = await response.json();
                this.stockList = data;
                this.total = data.length;
            } catch (error) {
                this.$message.error('获取股票列表失败');
                console.error('获取股票列表失败:', error);
            } finally {
                this.loading = false;
            }
        },

        // 添加股票
        async submitForm() {
            this.$refs.stockForm.validate(async (valid) => {
                if (valid) {
                    try {
                        const response = await fetch('http://localhost:5000/api/settings/stocks', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json'
                            },
                            body: JSON.stringify({
                                code: this.stockForm.code,
                                name: this.stockForm.name
                            })
                        });

                        if (!response.ok) {
                            const error = await response.json();
                            throw new Error(error.error || '添加失败');
                        }

                        this.$message.success('添加成功');
                        this.resetForm();
                        this.fetchStockList();
                    } catch (error) {
                        this.$message.error(error.message || '添加股票失败');
                        console.error('添加股票失败:', error);
                    }
                }
            });
        },

        // 重置表单
        resetForm() {
            this.$refs.stockForm.resetFields();
        },

        // 编辑股票
        handleEdit(index, row) {
            this.editingStock = {
                code: row.code,
                name: row.name,
                index: index
            };
            this.editDialogVisible = true;
        },

        // 提交编辑
        async submitEdit() {
            if (!this.editingStock.name.trim()) {
                this.$message.error('股票名称不能为空');
                return;
            }

            try {
                const response = await fetch(`http://localhost:5000/api/settings/stocks/${this.editingStock.code}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        name: this.editingStock.name
                    })
                });

                if (!response.ok) {
                    throw new Error('更新失败');
                }

                this.$message.success('修改成功');
                this.editDialogVisible = false;
                this.fetchStockList();
            } catch (error) {
                this.$message.error('更新股票失败');
                console.error('更新股票失败:', error);
            }
        },

        // 删除股票
        handleDelete(index, row) {
            this.$confirm('确认删除该股票?', '提示', {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
            }).then(async () => {
                try {
                    const response = await fetch(`http://localhost:5000/api/settings/stocks/${row.code}`, {
                        method: 'DELETE'
                    });

                    if (!response.ok) {
                        throw new Error('删除失败');
                    }

                    this.$message.success('删除成功');
                    this.fetchStockList();
                } catch (error) {
                    this.$message.error('删除股票失败');
                    console.error('删除股票失败:', error);
                }
            }).catch(() => {
                // 取消删除
            });
        },

        // 取消编辑
        cancelEdit() {
            this.editDialogVisible = false;
            this.editingStock = {
                code: '',
                name: '',
                index: -1
            };
        },

        // 处理分页变化
        handleCurrentChange(val) {
            this.currentPage = val;
        },

        // 其他方法保持不变...
        async loadStockList() {
            try {
                const response = await fetch('/api/settings/stocks');
                if (!response.ok) throw new Error('加载失败');
                const data = await response.json();
                this.stockList = data;
                this.total = data.length;
            } catch (error) {
                this.$message.error('加载股票列表失败');
                console.error('Error:', error);
            }
        }
    },
    mounted() {
        // 组件加载时获取股票列表
        this.fetchStockList();
    }
}); 