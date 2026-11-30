# Backup cấu hình node Proxmox (pmxcfs, network, corosync) trước khi có sự cố

[← Mục lục](../../README.md) · Runbook

**Mục tiêu:** Có sẵn bản sao cấu hình của từng node để khi hỏng đĩa boot có thể dựng lại đúng hostname, IP, network và đối chiếu cấu hình cluster.

**Điều kiện trước khi làm:** Làm định kỳ và sau mỗi lần đổi network/cluster. Lưu bản backup ra ngoài node (PBS, NAS, máy quản trị), không chỉ trên đĩa boot. File chứa khóa riêng: giữ ở nơi kiểm soát quyền truy cập.

## Các bước

1. Tạo thư mục backup có ngày

```bash
mkdir -p /root/cfg-backup-$(date +%F)
```

2. Lưu cấu hình mạng, hosts và thông tin phiên bản

```bash
cp /etc/network/interfaces /etc/hosts /root/cfg-backup-$(date +%F)/
pveversion -v > /root/cfg-backup-$(date +%F)/pveversion.txt
```

3. Lưu cấu hình cluster: thư mục /etc/pve (đọc từ pmxcfs), corosync và cơ sở dữ liệu pmxcfs

```bash
tar -czf /root/cfg-backup-$(date +%F)/etc-pve.tgz -C / etc/pve
tar -czf /root/cfg-backup-$(date +%F)/corosync.tgz -C / etc/corosync
tar -czf /root/cfg-backup-$(date +%F)/pve-cluster.tgz -C / var/lib/pve-cluster
```

4. Lưu SSH của root (khóa, known_hosts)

```bash
tar -czf /root/cfg-backup-$(date +%F)/root-ssh.tgz -C / root/.ssh
```

5. Chép thư mục backup ra ngoài node và kiểm tra giải nén được

```bash
tar -tzf /root/cfg-backup-$(date +%F)/etc-pve.tgz
```

6. Khi node hỏng đĩa boot trong cluster: cài lại cùng phiên bản, khôi phục /etc/network/interfaces và /etc/hosts từ backup, rồi join lại cluster theo case dựng lại node (cấu hình /etc/pve sẽ tự đồng bộ về từ cluster). Chỉ khôi phục /var/lib/pve-cluster cho node đơn lẻ, khi pve-cluster đã dừng

```bash
cp /root/interfaces /etc/network/interfaces
ifreload -a
```

## Lưu ý

config.db của pmxcfs đang được ghi khi dịch vụ chạy; bản tar khi dịch vụ chạy thường dùng được nhưng nên chụp lúc ít thay đổi. Không chép đè /var/lib/pve-cluster lên một node đang là thành viên cluster: cấu hình cluster luôn lấy từ các node còn quorum. /etc/pve/priv chứa khóa riêng và keyring, bảo vệ bản backup như mật khẩu. Proxmox Backup Server (từ PVE 8 có client) có thể backup thư mục cấu hình định kỳ.

## Nguồn tham khảo

- [Proxmox VE Admin Guide](https://pve.proxmox.com/pve-docs/pve-admin-guide.html)

<!-- từ khóa: backup cấu hình host config pve-cluster config.db /etc/pve corosync network interfaces hosts restore node hỏng đĩa boot -->
