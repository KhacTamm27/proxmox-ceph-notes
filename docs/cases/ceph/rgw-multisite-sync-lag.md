# RGW multisite không đồng bộ: sync tụt shard, sync error, permission denied

[← Mục lục](../../../README.md) · Case study Ceph

**Triệu chứng:** radosgw-admin sync status báo data/metadata is behind on N shards hoặc recovering kéo dài; object mới ở site chính không thấy ở site phụ; log RGW có failed to sync object, Operation canceled hoặc Permission denied.

**Nguyên nhân hay gặp:** Mạng/endpoint giữa hai zone lỗi, key của system user lệch giữa các zone, period chưa commit sau khi đổi cấu hình, RGW chưa restart sau khi đổi realm, hoặc một vài bucket lỗi riêng.

## Các bước xử lý

1. Xem tổng quan: shard nào tụt, có recovering hay không (recovering là đang tự retry, chưa cần can thiệp)

```bash
radosgw-admin sync status
```

2. Xem danh sách lỗi sync và log RGW để biết bucket/object nào lỗi

```bash
radosgw-admin sync error list
journalctl -u ceph-radosgw@rgw.<name> --since "30 min ago"
```

3. Đi sâu một shard tụt hoặc một bucket cụ thể

```bash
radosgw-admin data sync status --source-zone=<zone> --shard-id=<n>
radosgw-admin bucket sync status --bucket=<bucket>
```

4. Kiểm tra endpoint và kết nối giữa hai zone (curl tới endpoint zone kia phải trả về XML)

```bash
radosgw-admin zonegroup get
curl -s <zone-endpoint>
```

5. Permission denied (13): so access/secret của system user trong zone get với user info ở site chính; sửa xong thì commit period và restart RGW ở cả hai site

```bash
radosgw-admin zone get
radosgw-admin period update --commit
systemctl restart ceph-radosgw@rgw.<name>
```

6. Một bucket kẹt: ép sync riêng bucket đó, theo dõi lại

```bash
radosgw-admin bucket sync run --bucket=<bucket> --source-zone=<zone>
radosgw-admin bucket sync status --bucket=<bucket>
```

7. Sau khi đã xử lý, dọn lỗi cũ để lần sau nhìn rõ lỗi mới

```bash
radosgw-admin sync error trim
```

8. Biện pháp cuối (cả zone lệch nặng, đã xác định nguyên nhân): ép full sync lại từ zone nguồn rồi restart RGW ở zone đích; rất tốn băng thông, làm ngoài giờ

```bash
radosgw-admin data sync init --source-zone=<zone>
systemctl restart ceph-radosgw@rgw.<name>
```

## Tham khảo nhanh

- **failed to sync bucket instance: (125) Operation canceled:** Mất kết nối giữa hai zone; kiểm tra mạng, endpoint, firewall.
- **data sync: ERROR: failure in sync, backing out (sync_status=2):** ENOENT: object đã bị xóa trước khi kịp sync, thường bỏ qua được.
- **data sync: ERROR: failed to sync object:** Không lấy được object từ RGW zone kia hoặc không ghi được vào RADOS; tự retry, xem sync error list.
- **failed to fetch remote data log info: ret=11:** EAGAIN từ phía RGW kia, tự retry; chỉ xử lý nếu kéo dài.
- **meta sync: failed to read mdlog info (2) No such file or directory:** Shard mdlog chưa được tạo, không có gì để sync; không phải lỗi.
- **(13) Permission denied khi realm pull hoặc sync:** Key system user lệch giữa các zone, hoặc đổi realm ở zone master mà RGW chưa restart.
- **EBUSY:** Sync đang chạy ở RGW khác; bình thường.
- **bucket sync status vẫn báo tụt dù dữ liệu đã khớp:** Ghi thử một object nhỏ vào bucket để trạng thái cập nhật.

## Lưu ý

Trên Proxmox, RGW chạy bằng systemd (ceph-radosgw@rgw.<name>), không có lệnh ceph orch như cephadm. data sync init và metadata sync init không xóa dữ liệu nhưng ép đồng bộ lại toàn bộ; Red Hat khuyên liên hệ hỗ trợ trước khi chạy trên production. Không ghi access/secret của system user vào tài liệu hoặc lịch sử shell (realm pull nhận key trên dòng lệnh).

## Nguồn tham khảo

- [Ceph docs: Multi-site](https://docs.ceph.com/en/latest/radosgw/multisite/)
- [Ceph docs: radosgw-admin](https://docs.ceph.com/en/latest/man/8/radosgw-admin/)

<!-- từ khóa: rgw multisite sync không đồng bộ tụt shard behind shards recovering sync error data sync bucket sync realm pull permission denied 13 operation canceled 125 failed to sync object zone secondary primary s3 hai site -->
