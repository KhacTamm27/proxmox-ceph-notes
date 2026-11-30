# Khôi phục quorum MON Ceph khi chỉ còn 1 MON sống (sửa monmap)

[← Mục lục](../../README.md) · Runbook

**Mục tiêu:** Đưa Ceph hoạt động lại khi đa số MON đã hỏng vĩnh viễn (không khởi động lại được) nhưng còn ít nhất một MON có dữ liệu tốt, bằng cách sửa monmap cho MON còn lại tự đủ quorum.

**Điều kiện trước khi làm:** Chỉ làm khi đã chắc các MON kia không thể cứu (đĩa hỏng, node chết hẳn) và đã thử khởi động lại chúng. Có console vào node MON còn sống. Thao tác khó hoàn tác: backup thư mục MON trước. Nếu MỌI MON đều mất dữ liệu, đây không phải quy trình phù hợp (xem ghi chú).

## Các bước

1. Xác định MON còn sống và trạng thái của nó qua admin socket (ceph -s thường treo)

```bash
ceph daemon mon.<mon-id> mon_status
```

2. Dừng MON còn sống và backup nguyên thư mục dữ liệu của nó ra chỗ an toàn

```bash
systemctl stop ceph-mon@<mon-id>
cp -a /var/lib/ceph/mon/ceph-<mon-id> /root/mon-backup-<mon-id>
```

3. Xuất monmap hiện tại và xem danh sách MON trong đó

```bash
ceph-mon -i <mon-id> --extract-monmap /tmp/monmap
monmaptool --print /tmp/monmap
```

4. Xóa các MON đã chết khỏi monmap (lặp cho từng MON hỏng)

```bash
monmaptool /tmp/monmap --rm <dead-mon-id>
```

5. Nạp monmap mới vào MON còn sống, trả quyền thư mục cho user ceph rồi khởi động

```bash
ceph-mon -i <mon-id> --inject-monmap /tmp/monmap
chown -R ceph:ceph /var/lib/ceph/mon/ceph-<mon-id>
systemctl start ceph-mon@<mon-id>
```

6. Kiểm tra quorum 1/1 và cluster trả lời; OSD không lên thì restart OSD

```bash
ceph -s
ceph mon stat
ceph osd stat
```

7. Dọn cấu hình MON cũ trong /etc/pve/ceph.conf (mon_host và section [mon.<id>] của MON đã chết), rồi tạo lại MON trên các node khác cho đủ 3

```bash
cat /etc/pve/ceph.conf
pveceph mon create
ceph mon stat
```

## Lưu ý

Không chạy trên MON đang có quorum; không inject monmap vào nhiều MON khác nhau với nội dung khác nhau (gây split-brain). Nếu tạo lại MON trên GUI báo đã tồn tại, gỡ MON ma bằng ceph mon remove <id> trước. Khi toàn bộ MON mất dữ liệu nhưng OSD còn nguyên, Ceph có quy trình riêng dựng lại MON store từ OSD (ceph-objectstore-tool --op update-mon-db và ceph-monstore-tool rebuild); quy trình đó dài và rủi ro, làm theo tài liệu Ceph "Recovery using OSDs" và chuẩn bị lại keyring MGR/MDS/RGW sau khi khôi phục.

## Nguồn tham khảo

- [Ceph docs: Troubleshooting monitors (Removing monitors from an unhealthy cluster)](https://docs.ceph.com/en/latest/rados/operations/add-or-rm-mons/)
- [Ceph docs: Monitor store failures, recovery using OSDs](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/)

<!-- từ khóa: ceph mon mất quorum monmap extract inject monmaptool ceph -s treo 2/3 mon chết recovery mon khôi phục -->
