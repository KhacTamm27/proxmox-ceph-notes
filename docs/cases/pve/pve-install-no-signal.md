# Cài Proxmox VE qua IPMI/iDRAC/iLO: màn hình đen hoặc NO SIGNAL

[← Mục lục](../../../README.md) · Case study Proxmox cluster

**Triệu chứng:** Chọn Install Proxmox VE xong thì console IPMI/iDRAC đen hẳn hoặc báo NO SIGNAL; server vẫn bật, không có thông báo lỗi.

**Nguyên nhân hay gặp:** Kernel của bộ cài bật chế độ đồ họa sớm (KMS) và nạp driver card VGA onboard (ASPEED, Matrox G200), đổi độ phân giải làm KVM ảo của IPMI/iDRAC mất tín hiệu. Không phải lỗi ISO hay phần cứng.

## Các bước xử lý

1. Ở menu GRUB của bộ cài, đưa con trỏ tới dòng Install Proxmox VE (Graphical hoặc Terminal UI), KHÔNG nhấn Enter, nhấn phím e để sửa dòng lệnh boot

2. Tìm dòng bắt đầu bằng linux ... ro quiet, thay chữ quiet bằng nomodeset. Với Dell C6525 (Matrox G200) thay quiet bằng chuỗi: nomodeset mgag200.modeset=0 video=efifb:off

3. Nhấn Ctrl+X hoặc F10 để boot với tham số mới; bộ cài hiện lại bình thường, cài như thường lệ

4. Nếu sau khi cài xong, lần boot đầu cũng đen màn hình console: sửa tương tự ở GRUB của hệ đã cài, rồi thêm nomodeset vào tham số kernel cố định (GRUB hoặc systemd-boot tùy cách boot)

```bash
proxmox-boot-tool status
cat /proc/cmdline
```

## Lưu ý

nomodeset chỉ tắt chế độ đồ họa sớm, không ảnh hưởng VM. Thông thường chỉ cần cho lúc cài; giữ cố định khi console IPMI tiếp tục mất hình sau khi cài. Với hệ boot ZFS dùng systemd-boot, tham số kernel nằm trong /etc/kernel/cmdline và cần proxmox-boot-tool refresh; với GRUB sửa GRUB_CMDLINE_LINUX_DEFAULT trong /etc/default/grub rồi update-grub.

## Nguồn tham khảo

- [Proxmox VE Admin Guide](https://pve.proxmox.com/pve-docs/pve-admin-guide.html)

<!-- từ khóa: cài đặt proxmox install iso ipmi idrac ilo supermicro dell hpe màn hình đen no signal treo installer nomodeset kms aspeed matrox mgag200 c6525 -->
