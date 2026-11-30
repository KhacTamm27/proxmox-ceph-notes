# Bảng mã lỗi S3 thường gặp từ RGW và cách xử lý

[← Mục lục](../../../README.md) · Case study Ceph

**Triệu chứng:** Ứng dụng hoặc client S3 (aws cli, rclone, s3cmd, PBS) báo một mã lỗi S3 cụ thể khi tạo bucket, upload hoặc đọc object.

**Nguyên nhân hay gặp:** Mỗi mã lỗi S3 chỉ ra một nhóm nguyên nhân riêng: sai key, sai endpoint hoặc kiểu địa chỉ bucket, lệch giờ, vượt hạn mức, tên bucket trùng, object quá lớn cho một lần PUT, hoặc RGW đang quá tải.

## Các bước xử lý

1. Xác định user đang dùng key nào và trạng thái user

```bash
radosgw-admin user list
radosgw-admin user info --uid=<uid>
```

2. Kiểm tra bucket tồn tại, owner và số liệu

```bash
radosgw-admin bucket stats --bucket=<bucket>
radosgw-admin metadata get bucket:<bucket>
```

3. Lệch giờ: so giờ client và node RGW (cho phép lệch tối đa khoảng 15 phút)

```bash
timedatectl
chronyc tracking
```

4. Hạn mức: xem quota và số bucket của user

```bash
radosgw-admin user stats --uid=<uid> --sync-stats
```

5. Xem log RGW đúng thời điểm lỗi để biết request nào bị từ chối

```bash
journalctl -u ceph-radosgw@rgw.<name> --since "30 min ago"
```

## Tham khảo nhanh

- **403 InvalidAccessKeyId:** Access key không tồn tại ở RGW này: sai key, user bị xóa, hoặc client trỏ nhầm endpoint/zone.
- **403 SignatureDoesNotMatch:** Sai secret, lệch giờ, hoặc proxy (nginx) đổi Host/header; thử path-style và proxy_set_header Host $host. Xem case RGW 403.
- **403 AccessDenied / UserSuspended:** Không có quyền trên bucket (policy/ACL) hoặc user đang suspended.
- **403 QuotaExceeded:** Vượt quota user/bucket: user stats --sync-stats, quota set.
- **403 RequestTimeTooSkewed:** Giờ client và RGW lệch quá 15 phút: đồng bộ NTP.
- **404 NoSuchBucket / NoSuchKey:** Bucket/object không có, sai tên, sai endpoint; hiếm khi do index lệch (bucket check).
- **409 BucketAlreadyExists:** Tên bucket là duy nhất trên toàn RGW, kể cả bucket của user khác; chọn tên khác.
- **400 TooManyBuckets:** Vượt max-buckets của user (mặc định 1000): user modify --max-buckets.
- **400 EntityTooLarge:** Một lần PUT tối đa 5 GiB; file lớn phải dùng multipart upload.
- **503 SlowDown / timeout:** RGW hoặc index shard quá tải, reshard đang chạy hoặc cụm Ceph có vấn đề. Xem case RGW 503.
- **Multipart upload dở dang chiếm dung lượng:** Thêm rule lifecycle AbortIncompleteMultipartUpload cho bucket.

## Lưu ý

Phần lớn mã lỗi là đúng hành vi của S3, không phải RGW hỏng: nên xem mã lỗi và thời điểm trong log client trước khi restart dịch vụ. Không dán output user info (có secret key) vào ticket.

## Nguồn tham khảo

- [Ceph docs: S3 API error codes](https://docs.ceph.com/en/latest/radosgw/s3/)
- [Ceph docs: radosgw-admin](https://docs.ceph.com/en/latest/man/8/radosgw-admin/)

<!-- từ khóa: s3 error code mã lỗi s3 InvalidAccessKeyId NoSuchBucket NoSuchKey BucketAlreadyExists TooManyBuckets EntityTooLarge RequestTimeTooSkewed SlowDown QuotaExceeded AccessDenied SignatureDoesNotMatch 400 403 404 409 503 multipart -->
