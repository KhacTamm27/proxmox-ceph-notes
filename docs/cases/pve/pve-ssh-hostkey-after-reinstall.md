# Cài lại OS một node: Shell trên GUI và migrate lỗi do SSH host key cũ

[← Mục lục](../../../README.md) · Case study Proxmox cluster

**Triệu chứng:** Sau khi cài lại OS và join lại cùng tên: mở Shell node đó từ GUI node khác lỗi, migrate VM báo Host key verification failed hoặc REMOTE HOST IDENTIFICATION HAS CHANGED.

**Nguyên nhân hay gặp:** Node mới sinh SSH host key mới nhưng các node khác (và file known_hosts dùng chung của cluster) vẫn giữ key cũ của cùng hostname/IP.

## Các bước xử lý

1. Trên node vừa join lại: cập nhật chứng chỉ và known_hosts của cluster

```bash
pvecm updatecerts --force
```

2. Trên từng node khác còn báo lỗi: xóa key cũ của node đó khỏi known_hosts (theo cả hostname và IP)

```bash
ssh-keygen -f /root/.ssh/known_hosts -R <node>
ssh-keygen -f /root/.ssh/known_hosts -R <ip>
```

3. SSH thử một lần bằng alias đúng hostname để ghi lại key mới, chấp nhận fingerprint sau khi đối chiếu

```bash
ssh -o HostKeyAlias=<node> root@<ip> true
```

4. Thử lại Shell trên GUI và migrate một VM thử

```bash
qm migrate <vmid> <node> --online
```

## Lưu ý

Chỉ xóa key khi chắc chắn node đã được cài lại thật; cảnh báo host key thay đổi bất ngờ có thể là dấu hiệu bị giả mạo. Đối chiếu fingerprint qua console IPMI (ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub).

## Nguồn tham khảo

- [Proxmox VE Admin Guide](https://pve.proxmox.com/pve-docs/pve-admin-guide.html)

<!-- từ khóa: ssh host key known_hosts remote host identification has changed cài lại os reinstall shell gui migrate lỗi host key verification failed updatecerts -->
