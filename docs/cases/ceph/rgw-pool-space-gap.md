# Pool RGW chiếm nhiều dung lượng hơn tổng các bucket (GC, multipart dở, orphan)

[← Mục lục](../../../README.md) · Case study Ceph

**Triệu chứng:** ceph df cho pool *.rgw.buckets.data lớn hơn nhiều so với tổng size của bucket stats; xóa object rồi mà dung lượng không giảm.

**Nguyên nhân hay gặp:** Object đã xóa còn nằm chờ garbage collection; multipart upload bị bỏ dở; object RADOS mồ côi (orphan) do lỗi hoặc sự cố cũ; cách tính khác nhau (bản sao, erasure coding, nén).

## Các bước xử lý

1. So dung lượng pool với tổng của các bucket (nhớ: ceph df tính cả bản sao trong RAW, STORED mới là dữ liệu thật)

```bash
ceph df detail
radosgw-admin bucket stats --bucket=<bucket>
```

2. Xem lượng object đang chờ GC; dọn ngay nếu nhiều (gồm cả mục chưa tới hạn)

```bash
radosgw-admin gc list --include-all
radosgw-admin gc process --include-all
```

3. Kiểm tra multipart upload dở dang (bằng client S3) và thêm lifecycle AbortIncompleteMultipartUpload

```bash
radosgw-admin lc get --bucket=<bucket>
radosgw-admin lc process --bucket=<bucket>
```

4. Tính lại số liệu của user/bucket nếu nghi số liệu cũ

```bash
radosgw-admin user stats --uid=<uid> --sync-stats
```

5. Cuối cùng mới tìm orphan (chỉ liệt kê, rất chậm trên cụm lớn; xóa orphan là thao tác riêng, cần backup và kiểm tra kỹ)

```bash
rgw-orphan-list <data-pool>
```

## Lưu ý

GC xử lý dần theo lịch (rgw_gc_obj_min_wait) nên dung lượng giảm chậm sau khi xóa hàng loạt là bình thường. Không xóa object RADOS bằng rados rm dựa trên một lần chạy orphan list mà chưa đối chiếu: có thể xóa nhầm dữ liệu đang dùng.

## Nguồn tham khảo

- [Ceph docs: radosgw-admin](https://docs.ceph.com/en/latest/man/8/radosgw-admin/)

<!-- từ khóa: rgw dung lượng pool lớn hơn bucket buckets.data không khớp dư dung lượng gc garbage collection multipart dở dang orphan mồ côi rgw-orphan-list xóa object không giảm dung lượng -->
