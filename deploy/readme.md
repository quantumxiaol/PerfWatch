# Deploy

使用supervisor

安装supervisor

```bash
sudo apt-get install supervisor
```

创建supervisor配置文件

启动管理

```bash
sudo supervisorctl start GPUMonitor
sudo supervisorctl status GPUMonitor
sudo supervisorctl stop GPUMonitor

sudo supervisorctl restart GPUMonitor
```
