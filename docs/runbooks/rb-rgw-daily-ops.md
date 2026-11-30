# RGW/S3 thao tác thường ngày: liệt kê user, bucket, tạo user, key, quota (có ví dụ)

[← Mục lục](../../README.md) · Runbook

**Mục tiêu:** Làm nhanh các việc hay gặp với S3 trên Ceph RGW: tra user và bucket, tạo user cho ứng dụng, cấp/xoay key, đặt quota, chuyển bucket sang chủ khác và tạm khóa user.

**Điều kiện trước khi làm:** Chạy trên node có cấu hình Ceph và keyring admin (node Proxmox trong cụm Ceph). Ví dụ dùng UID app-backup và bucket backup-db; thay bằng tên thật qua ô Điền giá trị. Output user info có secret key: không dán vào ticket/chat.

## Các bước

1. Chuẩn bị: RGW đang chạy, cụm khỏe, biết phiên bản để chọn lệnh phù hợp

```bash
systemctl status ceph-radosgw@rgw.<name>
ceph -s
ceph versions
```

2. Liệt kê user (ví dụ tìm UID của ứng dụng backup)

```bash
radosgw-admin user list
radosgw-admin user info --uid=<uid>
```

3. Liệt kê bucket: toàn cụm, của một user, và số liệu một bucket (size_kb_actual, num_objects, num_shards)

```bash
radosgw-admin bucket list
radosgw-admin bucket list --uid=<uid>
radosgw-admin bucket stats --bucket=<bucket>
```

4. Liệt kê vài object trong bucket để kiểm tra nhanh

```bash
radosgw-admin bucket list --bucket=<bucket> --max-entries=<n>
```

5. Tạo user mới cho ứng dụng (ví dụ uid app-backup, display-name "App backup"), output có access/secret key

```bash
radosgw-admin user create --uid=<uid> --display-name=<name>
radosgw-admin user modify --uid=<uid> --max-buckets=<n>
```

6. Cấp key mới (xoay key): tạo key mới, cập nhật client, chỉ xóa key cũ khi không còn dùng

```bash
radosgw-admin key create --uid=<uid> --key-type=s3 --gen-access-key --gen-secret
radosgw-admin key rm --uid=<uid> --access-key=<key>
```

7. Đặt quota cho user (ví dụ 500 GiB = 536870912000 byte, 1 triệu object) rồi BẬT quota

```bash
radosgw-admin quota set --quota-scope=user --uid=<uid> --max-size=<bytes> --max-objects=<n>
radosgw-admin quota enable --quota-scope=user --uid=<uid>
```

8. Quota riêng cho một bucket (khác với quota mặc định áp cho mọi bucket của user)

```bash
radosgw-admin quota set --quota-scope=bucket --bucket=<bucket> --max-size=<bytes>
radosgw-admin quota enable --quota-scope=bucket --bucket=<bucket>
```

9. Tính lại số liệu để quota phản ánh đúng dữ liệu hiện tại

```bash
radosgw-admin user stats --uid=<uid> --sync-stats
```

10. Chuyển bucket sang user khác: link rồi chown (chown cập nhật owner/ACL của object, bucket lớn chạy lâu)

```bash
radosgw-admin bucket link --bucket=<bucket> --uid=<uid>
radosgw-admin bucket chown --bucket=<bucket> --uid=<uid>
```

11. Tạm khóa user (dừng truy cập, giữ dữ liệu); mở lại khi xong

```bash
radosgw-admin user suspend --uid=<uid>
radosgw-admin user enable --uid=<uid>
```

12. Kiểm tra lại sau khi thay đổi: quota, suspended, key, số bucket

```bash
radosgw-admin user info --uid=<uid>
radosgw-admin bucket stats --bucket=<bucket>
```

## Tham khảo nhanh

- **ratelimit (user, bucket, anonymous):** Có từ Quincy 17.2. Bản cũ hơn không có lệnh ratelimit.
- **reshard stale-instances list/rm:** Có từ Luminous 12.2.11 / Mimic 13.2.5. Không dùng rm trên cụm multisite.
- **Reshard động khi chạy multisite:** Từ Reef 18.2 và cần bật feature resharding của zonegroup; bản cũ hơn phải reshard tay theo quy trình riêng.
- **bucket check --check-objects --fix:** Có từ lâu; Reef thêm bucket check olh và bucket check unlinked.
- **rgw-orphan-list:** Octopus 15 trở lên (backport Nautilus 14.2.13). Chỉ liệt kê, không xóa.
- **bucket logging:** Mới từ Squid 19, cú pháp còn thay đổi giữa các bản.
- **Tự kiểm tra trên cụm:** ceph versions để biết bản đang chạy; radosgw-admin --help | grep -i <từ khóa> để xem lệnh/tùy chọn có không; man radosgw-admin cho mô tả chi tiết.

## Lưu ý

max-size tính bằng byte (một số bản chấp nhận hậu tố như 500G; kiểm tra bằng --help trước). Quota chỉ có hiệu lực sau quota enable; số liệu quota cập nhật định kỳ, dùng user stats --sync-stats để tính lại ngay. max-buckets: mặc định 1000, 0 là không giới hạn, số âm là cấm tạo bucket. Xóa user hoặc bucket kèm --purge-data / --purge-objects là xóa dữ liệu thật, không hoàn tác.

## Nguồn tham khảo

- [Ceph docs: radosgw-admin](https://docs.ceph.com/en/latest/man/8/radosgw-admin/)
- [Ceph docs: RGW admin guide (rate limit, quota)](https://docs.ceph.com/en/latest/radosgw/admin/)

<!-- từ khóa: s3 rgw thao tác thường ngày liệt kê user list bucket danh sách bucket của user tạo user s3 cấp key quota user quota bucket chuyển bucket khóa user ví dụ radosgw-admin hướng dẫn -->
