# RGW/S3: giới hạn tốc độ (rate limit) cho user, bucket và truy cập ẩn danh

[← Mục lục](../../README.md) · Runbook

**Mục tiêu:** Giới hạn số request và băng thông mỗi phút cho một user, một bucket hoặc truy cập ẩn danh để một ứng dụng không chiếm hết RGW.

**Điều kiện trước khi làm:** Ceph Quincy 17.2 trở lên. Xác định trước mức giới hạn: đơn vị là mỗi phút và tính riêng cho TỪNG RGW instance (3 RGW sau load balancer thì tổng thực tế khoảng gấp 3). Báo trước cho chủ ứng dụng vì vượt giới hạn sẽ bị từ chối request.

## Các bước

1. Chuẩn bị: xác nhận phiên bản và lệnh ratelimit có trên cụm

```bash
ceph versions
radosgw-admin --help | grep -i <keyword>
```

2. Xem giới hạn hiện tại của user

```bash
radosgw-admin ratelimit get --ratelimit-scope=user --uid=<uid>
```

3. Đặt giới hạn cho user (ví dụ 600 thao tác đọc và 300 thao tác ghi mỗi phút) rồi BẬT; có thể thêm --max-read-bytes/--max-write-bytes để giới hạn băng thông

```bash
radosgw-admin ratelimit set --ratelimit-scope=user --uid=<uid> --max-read-ops=<n> --max-write-ops=<n>
radosgw-admin ratelimit enable --ratelimit-scope=user --uid=<uid>
```

4. Giới hạn riêng một bucket (ví dụ bucket public tải nhiều)

```bash
radosgw-admin ratelimit set --ratelimit-scope=bucket --bucket=<bucket> --max-read-ops=<n> --max-write-ops=<n>
radosgw-admin ratelimit enable --ratelimit-scope=bucket --bucket=<bucket>
radosgw-admin ratelimit get --ratelimit-scope=bucket --bucket=<bucket>
```

5. Giới hạn chung cho truy cập ẩn danh (không có key): đặt global rồi restart RGW lần lượt từng instance

```bash
radosgw-admin global ratelimit set --ratelimit-scope=anonymous --max-read-ops=<n>
radosgw-admin global ratelimit enable --ratelimit-scope=anonymous
systemctl restart ceph-radosgw@rgw.<name>
```

6. Kiểm tra sau khi áp: client vượt giới hạn sẽ nhận 503 SlowDown; xem log RGW và hỏi lại phía ứng dụng

```bash
radosgw-admin global ratelimit get
journalctl -u ceph-radosgw@rgw.<name> --since "30 min ago"
```

7. Rollback (gỡ giới hạn nếu ảnh hưởng dịch vụ)

```bash
radosgw-admin ratelimit disable --ratelimit-scope=user --uid=<uid>
```

## Tham khảo nhanh

- **Đơn vị:** max-*-ops: số request mỗi phút; max-*-bytes: số byte mỗi phút. 0 là không giới hạn.
- **Phạm vi:** Tính riêng cho từng RGW instance, không cộng dồn giữa các RGW.
- **Bắt buộc enable:** set chỉ lưu giá trị; phải ratelimit enable thì mới có hiệu lực.
- **Khi vượt giới hạn:** RGW trả 503 SlowDown; client S3 chuẩn sẽ tự thử lại chậm hơn.
- **Ưu tiên:** Giới hạn user và bucket kiểm tra độc lập; request bị chặn khi vượt một trong hai.
- **Phiên bản:** Quincy 17.2 trở lên. Bản cũ hơn chỉ có quota (dung lượng, số object), không có rate limit.

## Lưu ý

Thay đổi global (scope anonymous hoặc mặc định cho mọi user/bucket) được lưu trong cấu hình period: áp dụng sau khi restart RGW, cụm multisite cần radosgw-admin period update --commit. Đặt giới hạn quá thấp làm ứng dụng backup (PBS, Veeam, rclone) chạy chậm hoặc lỗi; thử ở mức cao trước rồi hạ dần, theo dõi log và phản hồi của ứng dụng.

## Nguồn tham khảo

- [Ceph docs: RGW admin guide (rate limit, quota)](https://docs.ceph.com/en/latest/radosgw/admin/)
- [Ceph docs: radosgw-admin](https://docs.ceph.com/en/latest/man/8/radosgw-admin/)

<!-- từ khóa: rate limit ratelimit giới hạn tốc độ s3 user bucket anonymous ẩn danh max-read-ops max-write-ops max-read-bytes max-write-bytes chặn user spam request 503 slowdown quincy -->
