const output = document.getElementById('output');
const input = document.getElementById('cmdInput');
const terminalBody = document.querySelector('.terminal-body');

// 注册表：左侧是用户输入的命令名，右侧是 docs 目录下真实的文件名
const packageRegistry = {
    "axiom.exe": "axiom.exe",
    "math.db": "axiom_source.db"
};

// 监听回车键
input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
        const cmd = input.value.trim();
        input.value = '';
        
        printLine(`[guest@axiom ~]$ ${cmd}`, '#FFF');
        
        if (cmd === '') return;

        if (cmd.startsWith('install ')) {
            const pkgName = cmd.replace('install ', '').trim();
            handleInstall(pkgName);
        } else if (cmd === 'help') {
            printLine('可用命令:', 'var(--dim-text)');
            printLine('  install <package>  - 下载并安装软件包', 'var(--dim-text)');
            printLine('  list               - 列出所有可用软件包', 'var(--dim-text)');
            printLine('  clear              - 清空屏幕', 'var(--dim-text)');
        } else if (cmd === 'list') {
            printLine('仓库中可用的软件包:', 'var(--text-color)');
            Object.keys(packageRegistry).forEach(pkg => {
                printLine(`  - ${pkg}`, '#FFF');
            });
        } else if (cmd === 'clear') {
            output.innerHTML = '';
        } else {
            printLine(`bash: ${cmd}: command not found`, 'var(--error)');
        }
        
        // 自动滚动到底部
        terminalBody.scrollTop = terminalBody.scrollHeight;
    }
});

function printLine(text, color = 'var(--dim-text)') {
    const p = document.createElement('p');
    p.style.color = color;
    p.textContent = text;
    output.appendChild(p);
}

function handleInstall(pkg) {
    if (packageRegistry[pkg]) {
        printLine(`正在获取 ${pkg} ...`, 'var(--text-color)');
        
        // 模拟网络延迟后触发下载
        setTimeout(() => {
            const link = document.createElement('a');
            link.href = `./${packageRegistry[pkg]}`; // 指向 docs 目录下的真实文件
            link.download = pkg;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);

            printLine(`[成功] 下载任务已创建: ${pkg}`, 'var(--success)');
            terminalBody.scrollTop = terminalBody.scrollHeight;
        }, 800);
        
    } else {
        printLine(`错误: 找不到软件包 '${pkg}'`, 'var(--error)');
        printLine(`输入 'list' 查看可用包。`, 'var(--dim-text)');
    }
}