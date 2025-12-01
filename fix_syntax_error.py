# coding=utf-8
# 修复dingyue.html中的语法错误
with open('templates/dingyue.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复语法错误 - 移除错误的代码片段
fixed_content = content.replace(
    '      deviceList.appendChild(backButton);\n    }\n        taskList.appendChild(taskItem);\n\n        // 添加点击事件，显示任务详细信息\n        taskItem.addEventListener(\'click\', function() {\n          showTaskInfo(task);\n        });\n      });\n\n      // 更新状态统计显示\n      document.getElementById(\'pendingCount\').textContent = pendingCount;\n      document.getElementById(\'runningCount\').textContent = runningCount;\n      document.getElementById(\'completedCount\').textContent = completedCount;\n      document.getElementById(\'failedCount\').textContent = failedCount;\n      document.getElementById(\'cancelledCount\').textContent = cancelledCount;\n    }\n\n    // 显示任务详细信息',
    '      deviceList.appendChild(backButton);\n    }\n\n    // 显示任务详细信息'
)

with open('templates/dingyue.html', 'w', encoding='utf-8') as f:
    f.write(fixed_content)

print('Fixed syntax error in dingyue.html')