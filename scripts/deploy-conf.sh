#!/bin/bash

# 加载参数配置
source "$(pwd)/scripts/params.sh"

# 定义基础路径
PROJECT_DIR=$(pwd)
VENV_PATH="$PROJECT_DIR/.venv"
LOG_DIR="$PROJECT_DIR/log"
TEMPLATE="$PROJECT_DIR/resource/supervisor_template.conf"
DEPLOY_DIR="$PROJECT_DIR/deploy"

# 创建部署目录和日志目录
mkdir -p "$DEPLOY_DIR" "$LOG_DIR"

# 获取当前用户
RUN_USER=$(whoami)


# 遍历每个服务
for PROGRAM_NAME in "${SERVICES[@]}"; do
    echo "⚙️ 正在处理服务: $PROGRAM_NAME"

    # 读取服务参数（使用变量名拼接）
    SCRIPT_NAME=$(eval echo \$${PROGRAM_NAME}_SCRIPT_NAME)
    COMMAND_ARGS=$(eval echo \$${PROGRAM_NAME}_COMMAND_ARGS)
    PYTHON_EXECUTABLE=$(eval echo \$${PROGRAM_NAME}_PYTHON_EXECUTABLE)

    # 输出文件路径
    OUTPUT="$DEPLOY_DIR/${PROGRAM_NAME}.conf"
    # OUTPUT="${PROGRAM_NAME}.conf"

    # 替换模板中的变量
    cat "$TEMPLATE" | \
        sed "s|{{PROGRAM_NAME}}|$PROGRAM_NAME|g" | \
        sed "s|{{VENV_PATH}}|$VENV_PATH|g" | \
        sed "s|{{PROJECT_DIR}}|$PROJECT_DIR|g" | \
        sed "s|{{PYTHON_EXECUTABLE}}|$PYTHON_EXECUTABLE|g" | \
        sed "s|{{SCRIPT_NAME}}|$SCRIPT_NAME|g" | \
        sed "s|{{COMMAND_ARGS}}|$COMMAND_ARGS|g" | \
        sed "s|{{RUN_USER}}|$RUN_USER|g" | \
        sed "s|{{LOG_DIR}}|$LOG_DIR|g" | \
        sed "s|{{ENVIRONMENT_VAR}}|$ENVIRONMENT_VAR|g" \
        > "$OUTPUT"

    echo "✅ 已生成配置文件: $OUTPUT"
done

echo "🎉 所有服务配置文件生成完成！"
echo "💡 提示：你也可以使用以下命令将配置文件复制到 Supervisor 目录"
echo "sudo cp -f $(realpath "$OUTPUT") /etc/supervisor/conf.d/"
