# Proxmox + Ceph command notes

Tài liệu cá nhân: 576 lệnh, 33 nhóm. Lệnh có ⚠ (29 lệnh) là lệnh phá hủy hoặc ảnh hưởng dịch vụ, đọc kỹ trước khi chạy.

**Mindmap tương tác (lọc lệnh, mở thẳng từng mục):** https://KhacTamm27.github.io/proxmox-ceph-notes/

## Trạng thái dự án

- Prototype đang ở Phase 2 pilot: backend chỉ đọc đã cài trên VM và chỉ gọi API khi operator chủ động yêu cầu.
- Bản cập nhật này bổ sung chọn một host cụ thể, xem trạng thái/uptime và giờ boot ước tính; cần cập nhật backend + giao diện mới lên VM để dùng luồng đó.
- URL/token/CA được cấu hình riêng trên VM, không lưu trong Git. Ứng dụng không chạy lệnh, reboot hoặc thay đổi cấu hình cluster.

## Cách tìm nhanh

- Mới bắt đầu: mở mindmap, chọn lối đi theo nhu cầu (tìm lệnh, sửa lỗi Proxmox/Ceph, cấu hình network); mở case để đọc triệu chứng, nguyên nhân, các bước và lưu ý.
- Tìm nội dung: gõ từ khóa tiếng Việt hoặc tiếng Anh vào ô tìm kiếm; truy vấn như `storage bị chậm` hoặc `VM crash` có thể hiện quy trình chẩn đoán ban đầu, lệnh đọc trạng thái và cách hiểu dấu hiệu. Mindmap tài liệu là trang tĩnh, không kết nối cluster.
- Prototype chẩn đoán nội bộ: `prototype/` có thể yêu cầu backend riêng lấy snapshot PVE chỉ đọc khi người vận hành bấm nút. Cần VPN, xác thực, token giới hạn và triển khai theo `prototype/DEPLOYMENT.md`; không nhúng token vào trình duyệt.
- Nhấn `/` để focus tìm kiếm, Enter để tới kết quả, Esc để xóa.
- Tra cứu nhóm lệnh: mở nhóm theo chủ đề; bấm lệnh để copy. Các nhóm Proxmox và Ceph có nhãn màu riêng.
- Mở nhanh qua URL: thêm `#B13` để tới nhóm lệnh (ví dụ RGW), hoặc `?q=scrub` để mở sẵn kết quả tìm kiếm.
- Trên GitHub: nhấn `t` để tìm file theo tên, nhấn `/` để tìm trong repo (gõ `crush`, `radosgw-admin user`).
- Lệnh có ⚠ hoặc hiển thị cảnh báo cần được đọc kỹ trước khi chạy trên cluster thật.

## Case study Ceph (lỗi và cách xử lý)

| Sự cố | Triệu chứng |
|---|---|
| [OSD down hoặc up/down liên tục (flapping)](docs/cases/ceph/osd-down-flapping.md) | ceph -s báo "N osds down", OSD lúc up lúc down, log có "wrongly marked me down" hoặc heartbeat_check no reply. |
| [PG inconsistent / scrub errors](docs/cases/ceph/pg-inconsistent.md) | HEALTH_ERR, "pg x.y is active+clean+inconsistent", "N scrub errors". |
| [Clock skew trên MON (lệch giờ)](docs/cases/ceph/clock-skew.md) | HEALTH_WARN "clock skew detected on mon.X", MON mất quorum chập chờn. |
| [Ceph nearfull / full / pool đầy](docs/cases/ceph/nearfull-full.md) | HEALTH_WARN "N osd(s) nearfull", HEALTH_ERR "full osd(s)", client không ghi được, backfill dừng. |
| [Slow ops / blocked requests (Ceph chậm, IO bị chặn)](docs/cases/ceph/slow-ops.md) | HEALTH_WARN "N slow ops", VM đơ hoặc IO chậm, "requests are blocked". |
| [Thay đĩa OSD hỏng](docs/cases/ceph/osd-replace-disk.md) | OSD down kéo dài, SMART báo lỗi hoặc dmesg có I/O error, cần thay đĩa vật lý. |
| [Ceph cảnh báo OSD device có nguy cơ hỏng](docs/cases/ceph/osd-device-health-warning.md) | Ceph báo device health hoặc thiết bị có dự đoán tuổi thọ thấp; một OSD vẫn up nhưng SMART/NVMe metrics xấu hoặc thiết bị bị đánh dấu out do dự đoán lỗi. |
| [PG degraded / undersized, recovery chậm](docs/cases/ceph/pg-degraded-recovery.md) | HEALTH_WARN "Degraded data redundancy", "N pgs undersized/degraded", "objects misplaced", recovery chạy lâu. |
| [Large omap objects (thường do bucket index RGW)](docs/cases/ceph/large-omap.md) | HEALTH_WARN "N large omap objects". |
| [RGW/S3 trả 503 hoặc timeout, upload lỗi](docs/cases/ceph/rgw-503.md) | Client S3 nhận 503/timeout, upload thất bại, RGW phản hồi chậm. |
| [MON down, ceph -s treo hoặc mất quorum Ceph](docs/cases/ceph/mon-down.md) | ceph -s đứng treo hoặc báo "1/3 mons down", "mon.X is down". |
| [OSD không lên sau reboot](docs/cases/ceph/osd-wont-start.md) | Sau reboot một số OSD vẫn down, systemctl báo failed hoặc start-limit-hit. |
| [VM treo IO do image RBD (watcher, lock, blocklist)](docs/cases/ceph/rbd-hang.md) | VM đơ hoặc không start vì đĩa RBD, lỗi "image is locked", "timeout" khi mở image. |
| [Cảnh báo PG không được scrub / deep-scrub kịp thời](docs/cases/ceph/deep-scrub-late.md) | HEALTH_WARN "N pgs not deep-scrubbed in time" hoặc "not scrubbed in time". |
| [Cảnh báo too many / too few PGs, chỉnh pg_num](docs/cases/ceph/pg-count.md) | HEALTH_WARN "too many PGs per OSD" hoặc "pool has too few/many pgs". |
| [Mạng Ceph: MTU không khớp, nghẽn hoặc rớt gói](docs/cases/ceph/network-mtu.md) | Slow ops hoặc OSD flapping chỉ liên quan một vài node, ping thường được nhưng IO lớn bị treo. |
| [RGW/S3 trả 403 (AccessDenied, SignatureDoesNotMatch, QuotaExceeded)](docs/cases/ceph/rgw-403.md) | Client S3 nhận 403 dù cluster khỏe: AccessDenied, SignatureDoesNotMatch hoặc QuotaExceeded. |
| [Xem lại Access Key và Secret Key của user S3](docs/cases/ceph/rgw-view-s3-keys.md) | Cần tra lại Access Key/Secret Key để cấu hình client S3 hoặc kiểm tra lỗi xác thực. |
| [Thêm OSD hoặc node mới làm chậm production](docs/cases/ceph/add-osd-throttle.md) | Sau khi thêm OSD hoặc node, VM chậm, nhiều PG backfilling, objects misplaced. |
| [PG down, peering kẹt hoặc unfound objects (mất nhiều OSD)](docs/cases/ceph/pg-down-incomplete.md) | HEALTH_ERR, "N pgs down", pg ở trạng thái down+peering, IO vào một số object bị treo; hoặc "N unfound" (objects unfound). |
| [BLUEFS_SPILLOVER: metadata RocksDB tràn sang đĩa chậm](docs/cases/ceph/bluefs-spillover.md) | HEALTH_WARN "BlueFS spillover detected on N OSD(s)", latency của các OSD HDD tăng. |
| [Cluster đầy khẩn cấp: ghi bị chặn (OSD_FULL), backfill_toofull](docs/cases/ceph/cluster-full-emergency.md) | HEALTH_ERR "full osd(s)", VM không ghi được, PG có backfill_toofull hoặc recovery_toofull nên recovery không chạy. |
| [Latency OSD cao, IOPS thấp do SSD consumer (không có PLP)](docs/cases/ceph/osd-latency-consumer-ssd.md) | ceph osd perf cho commit/apply latency hàng chục đến hàng trăm ms ở một số OSD, VM chậm, thỉnh thoảng slow ops, benchmark cho IOPS rất thấp. |
| [Nâng cấp Ceph trên Proxmox (ví dụ Reef lên Squid)](docs/cases/ceph/ceph-upgrade-pve.md) | Cần nâng cấp phiên bản Ceph mà không làm gián đoạn VM; sau nâng cấp có cảnh báo require-osd-release. |
| [Cờ bảo trì Ceph còn sót sau bảo trì (noout, noscrub, norecover...)](docs/cases/ceph/maintenance-flags-left.md) | HEALTH_WARN "noout,nobackfill,norecover,norebalance,noscrub,nodeep-scrub flag(s) set", PG không recover, cảnh báo scrub quá hạn. |
| [CephFS: MDS failover khi restart hoặc nâng cấp (max_mds lớn hơn 1)](docs/cases/ceph/cephfs-mds-restart.md) | Restart ceph-mds.target hoặc nâng cấp làm CephFS gián đoạn ngắn, trạng thái MDS tạm là replay, reconnect hoặc rejoin. |
| [Cụm lab ClusterTamm: từ HEALTH_ERR về HEALTH_OK](docs/cases/ceph/clustertamm-su-co-2026-11.md) | HEALTH_ERR, 1 monitor, insecure key types, PG inconsistent. |
| [RGW multisite không đồng bộ: sync tụt shard, sync error, permission denied](docs/cases/ceph/rgw-multisite-sync-lag.md) | radosgw-admin sync status báo data/metadata is behind on N shards hoặc recovering kéo dài; object mới ở site chính không thấy ở site phụ; log RGW có failed to sync object, Operation canceled hoặc Permission denied. |
| [Bảng mã lỗi S3 thường gặp từ RGW và cách xử lý](docs/cases/ceph/rgw-s3-error-codes.md) | Ứng dụng hoặc client S3 (aws cli, rclone, s3cmd, PBS) báo một mã lỗi S3 cụ thể khi tạo bucket, upload hoặc đọc object. |
| [Pool RGW chiếm nhiều dung lượng hơn tổng các bucket (GC, multipart dở, orphan)](docs/cases/ceph/rgw-pool-space-gap.md) | ceph df cho pool *.rgw.buckets.data lớn hơn nhiều so với tổng size của bucket stats; xóa object rồi mà dung lượng không giảm. |

## Case study Proxmox cluster (lỗi và cách xử lý)

| Sự cố | Triệu chứng |
|---|---|
| [Cluster Proxmox mất quorum](docs/cases/pve/pve-quorum-lost.md) | GUI báo "cluster not ready - no quorum", /etc/pve chuyển read-only, không start được VM, node hiện đỏ. |
| [Storage dùng chung giữa hai cluster Proxmox gây xung đột lock/VMID](docs/cases/pve/pve-storage-shared-clusters.md) | VM start/migrate hoặc thao tác storage thất bại bất thường; cùng một NFS export, LUN hoặc Ceph pool đang được cấu hình cho hai cluster Proxmox độc lập; VMID có thể trùng. |
| [Bảo trì hoặc reboot một node Proxmox + Ceph](docs/cases/pve/node-maintenance.md) | Cần reboot node để nâng cấp kernel hoặc thay phần cứng mà không làm gián đoạn VM và không kích hoạt rebalance. |
| [VM bị lock (backup/snapshot), không start hoặc migrate được](docs/cases/pve/vm-locked.md) | Báo "VM is locked (backup)" hoặc "(snapshot)", không start, stop, migrate hoặc xóa được. |
| [GUI Proxmox bị đăng xuất liên tục hoặc không đăng nhập được](docs/cases/pve/pve-gui-logout.md) | GUI bị đá ra sau một thời gian ngắn, báo "permission denied" hoặc "invalid ticket", trang tải chậm hoặc treo. |
| [Node Proxmox đầy ổ root, dịch vụ lỗi](docs/cases/pve/pve-disk-full.md) | "No space left on device", dịch vụ không start, không ghi được /etc/pve, GUI lỗi. |
| [Cấu hình mạng Proxmox: OVS/Linux bridge, bond, LACP và VLAN trunk](docs/cases/pve/pve-network-bridge-bond-vlan.md) | VM/CT mất mạng hoặc không nhận VLAN; host mất IP quản trị sau khi sửa /etc/network/interfaces; bond chỉ chạy một link hoặc LACP không lên; VLAN tag/trunk không thông suốt. |
| [Migrate VM thất bại](docs/cases/pve/migrate-fail.md) | Migrate báo lỗi, treo ở một phần trăm nào đó, hoặc không cho chọn node đích. |
| [VM không start được](docs/cases/pve/vm-wont-start.md) | qm start báo lỗi, task lỗi, VM dừng ngay sau khi bật. |
| [Node hoặc VM hiện dấu hỏi (unknown), GUI không cập nhật](docs/cases/pve/pvestatd-unknown.md) | Trong GUI node, VM hoặc storage hiện dấu (?) xám, số liệu không cập nhật dù VM vẫn chạy. |
| [HA: VM không tự chạy lại trên node khác, trạng thái error hoặc fence](docs/cases/pve/ha-no-restart.md) | Node chết nhưng VM HA không tự khởi động ở node khác, hoặc VM HA ở trạng thái error, freeze, fence. |
| [Backup vzdump lỗi hoặc treo](docs/cases/pve/backup-fail.md) | Job backup báo lỗi, chạy rất lâu, hoặc để lại VM bị lock. |
| [local-lvm (thin pool) đầy](docs/cases/pve/lvm-thin-full.md) | local-lvm gần 100%, VM bị I/O error hoặc treo, log có "thin pool ... out of space". |
| [Corosync link chập chờn, retransmit, node tự reboot (HA watchdog)](docs/cases/pve/corosync-flapping.md) | Log corosync có "Retransmit List", knet link down/up, "Token has not been received"; cluster mất quorum rồi phục hồi; các node có HA tự reboot cùng lúc. |
| [Xóa node hỏng và join lại cùng tên (node ma xám trong GUI)](docs/cases/pve/ghost-node-rejoin.md) | Đã pvecm delnode nhưng node vẫn hiện xám trong GUI; cài lại node cùng tên không join được hoặc báo lỗi SSH/chứng chỉ. |
| [Lỗi cfs-lock "got lock request timeout" (pmxcfs, HA, replication)](docs/cases/pve/cfs-lock-timeout.md) | Log có "cfs-lock ... error: got lock request timeout" (từ pvescheduler, pvestatd, ha-crm), tác vụ HA/replication/backup lỗi, GUI báo unknown. |
| [Nâng cấp Proxmox VE 8 lên 9 trong cluster có Ceph](docs/cases/pve/pve-upgrade-8to9.md) | Cần nâng cấp cluster Proxmox đang chạy production (có Ceph, HA) mà không gián đoạn dịch vụ. |
| [Một node chết hẳn (hỏng phần cứng): khôi phục dịch vụ](docs/cases/pve/node-dead-recovery.md) | Một node mất hoàn toàn (không bật lại được), VM trên node đó ngừng, GUI hiện node đỏ, Ceph báo OSD down và PG degraded. |
| [Node dừng: HA khởi động lại đồng loạt VM làm tràn RAM (domino)](docs/cases/pve/ha-domino.md) | Một node dừng hoặc bị fence, VM của nó tự bật lại trên các host còn lại, RAM các host đầy, hệ thống chậm hoặc sập lan sang node khác. |
| [PBS hỏng hoặc tắt: dựng PBS mới nhận lại Datastore S3 (adopt) và restore](docs/cases/pve/pbs-s3-recovery.md) | Máy PBS cũ lỗi phần cứng, cháy, hoặc chủ động tắt, cần khôi phục dữ liệu backup đang nằm trên bucket S3. |
| [LUN iSCSI mới hoặc Volume Group không hiện trên một số node (Shared LVM)](docs/cases/pve/lun-not-visible.md) | Sau khi thêm LUN hoặc mở rộng VG, một số node không thấy thiết bị hoặc không thấy VG, pvesm status báo storage lỗi. |
| [Storage NFS offline hoặc không thêm được vào Proxmox](docs/cases/pve/nfs-storage-offline.md) | Storage NFS hiện dấu hỏi hoặc offline, không thêm được vào Datacenter > Storage, lệnh pvesm status chậm hoặc treo. |
| [PBS S3: ENOENT hoặc Permission denied với cache, không thấy backup](docs/cases/pve/pbs-s3-permission.md) | Tạo hoặc mount datastore S3 báo ENOENT hoặc Permission denied, backup lỗi, hoặc PBS mới không thấy bản backup cũ. |
| [Console VM qua proxy không kết nối (màn hình đen, 401, 403, 404, 502, WebSocket đứt)](docs/cases/pve/console-proxy-fail.md) | Bấm Remote Console trên portal chỉ thấy màn hình đen, báo không kết nối, hoặc F12 > Network thấy vncproxy hoặc vncwebsocket lỗi (401, 403, 404, 502, không lên 101). |
| [PVE host hỏng đĩa boot, không có backup cấu hình: kiểm kê và dựng lại node](docs/cases/pve/pve-host-rebuild-no-config-backup.md) | Node Proxmox không khởi động do hỏng ổ boot, không có bản backup cấu hình node; VM hoặc dịch vụ Ceph trên node cần được khôi phục. |
| [Cài Proxmox VE qua IPMI/iDRAC/iLO: màn hình đen hoặc NO SIGNAL](docs/cases/pve/pve-install-no-signal.md) | Chọn Install Proxmox VE xong thì console IPMI/iDRAC đen hẳn hoặc báo NO SIGNAL; server vẫn bật, không có thông báo lỗi. |
| [Cài lại OS một node: Shell trên GUI và migrate lỗi do SSH host key cũ](docs/cases/pve/pve-ssh-hostkey-after-reinstall.md) | Sau khi cài lại OS và join lại cùng tên: mở Shell node đó từ GUI node khác lỗi, migrate VM báo Host key verification failed hoặc REMOTE HOST IDENTIFICATION HAS CHANGED. |

## Runbook (quy trình thao tác từng bước)

| Runbook | Mục tiêu |
|---|---|
| [Nâng cấp Ceph Quincy 17.2.8 → Reef 18.2.8 → Squid 19.2.4 trên PVE 8.4 (3 node, có CephFS)](docs/runbooks/rb-ceph-upgrade-quincy-reef-squid.md) | Nâng Ceph hai bước liên tiếp (Quincy lên Reef, rồi Reef lên Squid) trên cluster 3 node hyper-converged (mỗi node có MON, MGR, OSD, MDS), PVE giữ nguyên 8.4. Ghi chú gốc dừng ở PVE 8.4 + Squid 19.2.4; bước tiếp theo là pve8to9. |
| [Bảo trì production: tắt HA và đặt cờ bảo trì Ceph trước khi tắt node](docs/runbooks/rb-prod-maintenance.md) | Tắt hoặc reboot node trong môi trường production mà không kích hoạt fencing/HA di chuyển VM đồng loạt, và không để Ceph backfill/recovery không cần thiết. |
| [PBS: tạo Datastore S3 với local cache ZFS và backup từ PVE](docs/runbooks/rb-pbs-s3-datastore.md) | Dùng một bucket S3 (nhà cung cấp S3-compatible) làm datastore của PBS 4.x, có vùng đệm local cache trên ZFS, rồi thêm vào PVE và backup thử. |
| [Nâng cấp một node Proxmox VE từ 5.4 lên 8.x (qua 6, 7, 8) kèm ZFS](docs/runbooks/rb-pve5-to-8-single.md) | Nâng một node đơn Proxmox rất cũ (5.4, Debian stretch) lên 8.x theo chuỗi 5 lên 6 lên 7 lên 8, rồi import lại các zpool dữ liệu. |
| [SAN iSCSI + Shared LVM cho cluster Proxmox, và mở rộng dung lượng online (pvmove)](docs/runbooks/rb-san-iscsi-shared-lvm.md) | Cho 3 node Proxmox cùng đăng nhập một LUN iSCSI và dùng chung một Volume Group (Shared LVM) để chia volume cho VM; sau đó mở rộng dung lượng không mất dữ liệu, không downtime. |
| [NAS NFS làm storage dùng chung cho cluster Proxmox](docs/runbooks/rb-nas-nfs-storage.md) | Cho 3 node Proxmox mount chung một thư mục xuất từ NFS server, chứa trực tiếp file .qcow2 hoặc .raw của VM. Dễ triển khai, phù hợp lab hoặc tải vừa phải. |
| [Cấu hình Nginx proxy console cho VM Proxmox (noVNC qua portal)](docs/runbooks/rb-console-proxy-nginx.md) | Cho kỹ thuật hoặc khách hàng thao tác console VM ngay trên portal hoặc trang quản lý dịch vụ mà không phải mở thẳng giao diện Proxmox. Portal gửi URL kèm tiền tố tới Nginx proxy, Nginx bỏ tiền tố, rewrite đường dẫn API rồi chuyển xuống đúng node Proxmox (cổng 8006); mỗi node ứng với một cổng riêng trên proxy. |
| [Gỡ lỗi console: lấy ticket qua API, áp cookie, mở URL chuẩn rồi kiểm tra bằng F12](docs/runbooks/rb-console-ticket-debug.md) | Kiểm tra từng chặng của đường console (Proxmox, proxy, trình duyệt) mà không cần portal: tự lấy ticket đăng nhập, áp vào trình duyệt, mở URL chuẩn qua proxy và dùng DevTools (F12) để thấy chặng nào lỗi. |
| [ZFS: chọn RAID/vdev và tạo pool cho Proxmox](docs/runbooks/rb-zfs-vdev-layout.md) | Chọn bố cục ZFS phù hợp workload VM/CT, tạo pool mới an toàn và thêm pool làm storage trong Proxmox VE. |
| [ZFS RAIDZ: mở rộng vdev bằng cách gắn thêm disk](docs/runbooks/rb-zfs-raidz-expansion.md) | Mở rộng một RAIDZ vdev hiện có bằng tính năng RAIDZ expansion của OpenZFS khi hệ thống và pool hỗ trợ. |
| [ZFS: thêm hoặc gỡ L2ARC cache và hot spare](docs/runbooks/rb-zfs-cache-spare.md) | Quản lý thiết bị cache đọc L2ARC hoặc hot spare cho ZFS pool mà không nhầm với disk dữ liệu, SLOG hay backup. |
| [Proxmox boot ZFS mirror: kiểm tra trước khi thay disk rpool](docs/runbooks/rb-zfs-rpool-replace.md) | Thu thập thông tin và chuẩn bị an toàn cho việc thay disk trong rpool mirror của Proxmox VE. |
| [Proxmox ZFS replication: cấu hình và kiểm thử khôi phục VM](docs/runbooks/rb-pve-zfs-replication.md) | Cấu hình replication ZFS định kỳ giữa các node trong cùng cluster PVE và kiểm thử khả năng khôi phục mà không tạo VM trùng hoặc gây split-brain. |
| [P2V Linux/Ubuntu: chuyển disk vật lý thành VM trên Proxmox](docs/runbooks/rb-p2v-linux.md) | Tạo bản disk image nhất quán của máy Linux vật lý, import vào Proxmox VE và xác nhận VM mới boot/hoạt động trước khi dừng máy nguồn. |
| [P2V Windows: Disk2vhd, import VHDX và cài driver Proxmox](docs/runbooks/rb-p2v-windows.md) | Chuyển một máy Windows vật lý sang VM Proxmox bằng VHD/VHDX, giữ máy nguồn và kiểm thử bản sao trước khi cutover. |
| [V2V Hyper-V sang Proxmox bằng StarWind V2V Converter](docs/runbooks/rb-v2v-hyperv.md) | Chuyển VM từ Hyper-V sang Proxmox, giữ nguyên bản nguồn và kiểm thử VM đích trước khi chuyển dịch vụ. |
| [V2V VMware ESXi sang Proxmox bằng StarWind V2V Converter](docs/runbooks/rb-v2v-esxi.md) | Chuyển VM từ ESXi sang Proxmox bằng converter, kiểm thử trong môi trường cô lập và giữ nguyên nguồn để rollback. |
| [Di chuyển VM giữa hai cluster Proxmox bằng remote migration](docs/runbooks/rb-pve-cross-cluster-migrate.md) | Di chuyển VM giữa hai cluster PVE độc lập bằng remote migration, kiểm soát quyền API, mapping network/storage và cutover. |
| [Xóa node Proxmox khỏi cluster an toàn (VM, HA và Ceph)](docs/runbooks/rb-pve-remove-node.md) | Gỡ một node PVE khỏi cluster sau khi đã xử lý workload, HA và mọi dịch vụ Ceph gắn với node đó. |
| [Backup cấu hình node Proxmox (pmxcfs, network, corosync) trước khi có sự cố](docs/runbooks/rb-pve-config-backup.md) | Có sẵn bản sao cấu hình của từng node để khi hỏng đĩa boot có thể dựng lại đúng hostname, IP, network và đối chiếu cấu hình cluster. |
| [Khôi phục quorum MON Ceph khi chỉ còn 1 MON sống (sửa monmap)](docs/runbooks/rb-ceph-mon-recovery-monmap.md) | Đưa Ceph hoạt động lại khi đa số MON đã hỏng vĩnh viễn (không khởi động lại được) nhưng còn ít nhất một MON có dữ liệu tốt, bằng cách sửa monmap cho MON còn lại tự đủ quorum. |
| [RGW/S3 thao tác thường ngày: liệt kê user, bucket, tạo user, key, quota (có ví dụ)](docs/runbooks/rb-rgw-daily-ops.md) | Làm nhanh các việc hay gặp với S3 trên Ceph RGW: tra user và bucket, tạo user cho ứng dụng, cấp/xoay key, đặt quota, chuyển bucket sang chủ khác và tạm khóa user. |
| [RGW/S3: giới hạn tốc độ (rate limit) cho user, bucket và truy cập ẩn danh](docs/runbooks/rb-rgw-ratelimit.md) | Giới hạn số request và băng thông mỗi phút cho một user, một bucket hoặc truy cập ẩn danh để một ứng dụng không chiếm hết RGW. |

## Bài viết chuyên đề

| Bài viết | Nội dung | File đi kèm |
|---|---|---|
| [Giám sát S3 user ops bằng Ceph RGW Usage Exporter (Prometheus + Grafana)](docs/guides/s3-rgw-usage-monitoring.md) | Theo dõi ops/s, băng thông và tỉ lệ lỗi theo từng S3 user và bucket trên Ceph RGW. Exporter đọc usage log qua Admin Ops API, Prometheus lưu và cảnh báo, Grafana hiển thị. Gồm mô hình lab, luồng hoạt động, script triển khai tự động, các điểm cần double check, lỗi thường gặp, thay đổi cấu hình, thêm luật cảnh báo và sửa dashboard. | [`s3gw-prepare.sh`](tools/s3-rgw-usage/s3gw-prepare.sh), [`monitor-deploy.sh`](tools/s3-rgw-usage/monitor-deploy.sh), [`rgw-usage-alerts.yml`](tools/s3-rgw-usage/rgw-usage-alerts.yml), [`rgw-usage-dashboard.json`](tools/s3-rgw-usage/rgw-usage-dashboard.json) |
| [Ceph S3 Gateway qua NGINX reverse proxy và cache (OpenResty, aws-auth, VTS)](docs/guides/s3-nginx-cache-proxy.md) | Dựng Ceph RGW trên VM riêng, đặt OpenResty phía trước làm reverse proxy, cache object (nginx-aws-auth-module) và dashboard traffic (nginx-vts), kiểm thử bằng s3cmd và S3 Browser qua domain. Gồm sơ đồ và bảng IP, luồng xác thực và cache theo từng loại request, các bước triển khai, cấu hình đầy đủ, điểm cần double check (cache và quyền truy cập, upload lớn, cổng mở), lỗi thường gặp, thay đổi và tùy biến. | [`build-openresty.sh`](tools/s3-nginx-cache/build-openresty.sh), [`nginx.conf`](tools/s3-nginx-cache/nginx.conf), [`nginx-lua-file.lua`](tools/s3-nginx-cache/nginx-lua-file.lua), [`nginx-default.conf`](tools/s3-nginx-cache/conf.d/nginx-default.conf), [`nginx-vts-status.conf`](tools/s3-nginx-cache/conf.d/nginx-vts-status.conf), [`nginx.service`](tools/s3-nginx-cache/nginx.service), [`s3cfg.example`](tools/s3-nginx-cache/s3cfg.example) |

## Script tiện ích

| Script | Mục đích |
|---|---|
| [Kiểm tra tổng hợp host, storage và network/VLAN toàn cluster](docs/scripts/pve-cluster-inventory.md) | Tổng hợp node/host, datastore cluster, trạng thái và dung lượng datastore theo từng node, cùng interface VLAN và bridge VLAN-aware để kiểm tra cấu hình toàn cluster. Xuất kết quả ra màn hình và các file CSV. |
| [Liệt kê VLAN tag/trunks đang dùng trên toàn cluster](docs/scripts/list-vlan-tags.md) | Tổng hợp các VLAN ID có tag hoặc trunks trong cấu hình VM/CT trên mọi node Proxmox, giúp kiểm tra VLAN nào đang được sử dụng trước khi cấu hình switch hoặc bridge. |
| [Liệt kê cổng mạng vật lý đang UP (1Gb / 10Gb) trên mọi node cluster](docs/scripts/list-up-ports.md) | Kiểm tra nhanh card mạng vật lý nào đang UP và đạt tốc độ nào trên từng node của cluster (đọc danh sách node và IP từ /etc/pve/.members), để phát hiện cổng rớt tốc độ, đứt cáp hoặc cắm nhầm cổng. |
| [Menu Stop / Start / Status HA và Cluster (pve-ha-lrm, pve-ha-crm, pve-cluster, corosync) trên toàn cluster](docs/scripts/menu-ha.md) | Tắt hoặc bật đồng loạt HA và dịch vụ cluster trên mọi node đúng thứ tự khi bảo trì production, thay vì gõ tay từng node. Stop HA theo thứ tự LRM rồi CRM; start CRM, chờ bầu master, rồi LRM. Stop cluster theo thứ tự pve-cluster rồi corosync; start corosync rồi pve-cluster. Tương ứng các bước tắt HA và dừng cluster trong runbook bảo trì production. |
| [Kiểm tra NIC / bond / corosync link từng node (check-10Gb.sh)](docs/scripts/check-10gb.md) | Kiểm tra nhanh tình trạng mạng của toàn cluster Proxmox, mỗi node một dòng trong bảng; dùng trước và sau khi bảo trì mạng, thay switch/cáp/card, hoặc khi nghi ngờ LACP và link corosync có vấn đề. Script chỉ đọc thông tin, không đổi cấu hình. Cổng DATA lấy trực tiếp từ Linux bond hoặc OVS bond, không đoán theo tốc độ hay model card, nên chạy được trên phần cứng hỗn hợp và không cần ethtool. |

## Proxmox host

| ID | Nhóm | Lệnh | Gồm |
|---|---|---:|---|
| A1 | [Hệ thống và node](docs/proxmox/A01-system-and-node.md) | 21 | Phiên bản, Tải hệ thống, Thời gian, Dịch vụ, Node, Chứng chỉ, Nâng cấp, Kernel |
| A2 | [Cluster và corosync](docs/proxmox/A02-cluster-and-corosync.md) | 16 | Trạng thái, Link mạng cluster, Log, Cấu hình, Thành viên, Quorum, Phục hồi |
| A3 | [Máy ảo (qm)](docs/proxmox/A03-virtual-machines-qm.md) | 39 | Xem thông tin, Bật/tắt, Tạo mới, Cấu hình, Snapshot, Di chuyển (migrate), Guest agent, Console, Cloud-init, Nhập (import) |
| A4 | [Container (pct) và template](docs/proxmox/A04-containers-pct-and-templates.md) | 19 | Xem thông tin, Bật/tắt, Truy cập, Tạo mới, Cấu hình, Snapshot, Di chuyển (migrate), Xóa, Template |
| A5 | [Storage (pvesm)](docs/proxmox/A05-storage-pvesm.md) | 11 | Trạng thái, Cấu hình, Dò tìm, Volume |
| A6 | [Backup và khôi phục](docs/proxmox/A06-backup-and-restore.md) | 16 | vzdump, Khôi phục, Lịch chạy (job), PBS client, PBS server (chạy trên máy PBS), PBS server |
| A7 | [HA và replication](docs/proxmox/A07-high-availability-and-replication.md) | 19 | Trạng thái, Tài nguyên HA, Nhóm, Di chuyển, Bảo trì, Dịch vụ, Replication |
| A8 | [Mạng](docs/proxmox/A08-network.md) | 25 | Interface, Bridge, Bond, Cấu hình, NIC, Kiểm tra MTU, Băng thông, Cổng đang mở, Bắt gói, Đường đi mạng, Thiết bị lân cận, OVS, QoS |
| A9 | [Tường lửa](docs/proxmox/A09-firewall.md) | 5 | Trạng thái, Rule, Điều khiển |
| A10 | [Ổ đĩa và filesystem](docs/proxmox/A10-disks-and-filesystems.md) | 17 | Kiểm kê, Mức sử dụng, NVMe, SMART, LVM, ZFS, IO, Đo hiệu năng, Xóa sạch đĩa |
| A11 | [Phần cứng và hiệu năng](docs/proxmox/A11-hardware-and-performance.md) | 13 | CPU, Bộ nhớ, Tải hệ thống, Cảm biến, BMC, Log kernel |
| A12 | [Phân quyền (pveum)](docs/proxmox/A12-access-control-pveum.md) | 8 | User, Vai trò, Phân quyền, Token, Realm xác thực |
| A13 | [Task, log và API](docs/proxmox/A13-tasks-logs-and-api.md) | 10 | Task, Log, API |
| A14 | [Quản lý Ceph từ Proxmox (pveceph)](docs/proxmox/A14-ceph-management-from-proxmox-pveceph.md) | 16 | Cài đặt, MON, MGR, OSD, Pool, CephFS, Dịch vụ, Dọn dẹp |

## Ceph

| ID | Nhóm | Lệnh | Gồm |
|---|---|---:|---|
| B1 | [Sức khỏe và trạng thái](docs/ceph/B01-health-and-status.md) | 14 | Tổng quan, Sức khỏe, Dung lượng, Phiên bản, Log, Crash, Thời gian, Báo cáo |
| B2 | [MON](docs/ceph/B02-mon.md) | 10 | Trạng thái, Quorum, Admin socket, Bảo trì, Tính năng, Giao thức, Map |
| B3 | [MGR và module](docs/ceph/B03-mgr-and-modules.md) | 12 | Trạng thái, Điều khiển, Module, Cân bằng, IO, Tiến độ |
| B4 | [Trạng thái OSD](docs/ceph/B04-osd-status.md) | 22 | Cây, Mức sử dụng, Trạng thái, Thông tin, Sức khỏe thiết bị, Hiệu năng, Ngưỡng đầy, Danh sách chặn |
| B5 | [Cờ OSD và bảo trì](docs/ceph/B05-osd-flags-and-maintenance.md) | 15 | Cờ, Theo nhánh (subtree), Kiểm tra an toàn, Trạng thái, Trọng số |
| B6 | [Vòng đời OSD và thiết bị](docs/ceph/B06-osd-lifecycle-and-devices.md) | 18 | Kiểm kê, Tạo mới, Thay thế, Gỡ bỏ, Xóa sạch đĩa, Dịch vụ, BlueStore, Bảo trì, Device class |
| B7 | [Daemon OSD và hiệu năng (admin socket)](docs/ceph/B07-osd-daemon-and-performance-admin-socket.md) | 9 | Thao tác (ops), Hiệu năng, Cấu hình, Đo hiệu năng, Heartbeat |
| B8 | [CRUSH map](docs/ceph/B08-crush-map.md) | 19 | Xem, Rule, Bucket, File map |
| B9 | [Pool](docs/ceph/B09-pools.md) | 18 | Xem, Tạo mới, Thiết lập, Tự co giãn PG, Hạn mức (quota), Đổi tên, Xóa, Mức sử dụng |
| B10 | [Placement group (PG)](docs/ceph/B10-placement-groups.md) | 16 | Tóm tắt, Liệt kê, Ánh xạ, Chi tiết, Scrub, Sửa lỗi, Ưu tiên, Upmap |
| B11 | [Recovery, scrub và tinh chỉnh cấu hình](docs/ceph/B11-recovery-scrub-and-config-tuning.md) | 12 | Cấu hình, Backfill, Phục hồi, mClock, Scrub |
| B12 | [RBD (đĩa VM)](docs/ceph/B12-rbd-vm-disks.md) | 26 | Liệt kê, Thông tin, Snapshot, Nhân bản, Sao chép, Đổi kích thước, Dung lượng, Thùng rác, Xóa, Hiệu năng, Đo hiệu năng, Ánh xạ |
| B13 | [RGW và S3: user, bucket, quota](docs/ceph/B13-rgw-and-s3-radosgw-admin.md) | 79 | Dịch vụ & cấu hình, User, Khóa & quyền admin, Bucket & object, Index & chia shard, Hạn mức & giới hạn tốc độ, Mức sử dụng, Dọn rác & vòng đời, Placement & dữ liệu dư |
| B19 | [RGW multisite (đồng bộ zone)](docs/ceph/B19-rgw-multisite-sync.md) | 18 | Cấu trúc zone, Trạng thái đồng bộ, Thay đổi cấu hình, Khôi phục đồng bộ |
| B14 | [CephFS](docs/ceph/B14-cephfs.md) | 8 | Trạng thái, Tạo mới, Subvolume, Chuyển dự phòng, Xóa |
| B15 | [Xác thực (cephx)](docs/ceph/B15-authentication-cephx.md) | 6 | Liệt kê, Xem, Tạo mới, Thay đổi, Xóa |
| B16 | [Benchmark và rados cấp thấp](docs/ceph/B16-benchmarks-and-low-level-rados.md) | 12 | Đo hiệu năng, Object, Omap |
| B17 | [Nâng cấp và tương thích](docs/ceph/B17-upgrade-and-compatibility.md) | 8 | Phiên bản, Phiên bản, Client, Trước nâng cấp, Sau nâng cấp |
| B18 | [Xử lý sự cố nhanh](docs/ceph/B18-troubleshooting-shortlist.md) | 19 | HEALTH_WARN, Slow ops, OSD chập chờn, PG bị kẹt, Thiếu bản sao, Gần đầy, Large omap, Lệch giờ, MON down, Client bị treo |

## Thêm tài liệu mới: đặt ở đâu

Chọn loại theo nội dung, mỗi loại có một chỗ cố định nên mindmap, ô tìm kiếm và README tự cập nhật sau khi build:

| Nội dung mới | Đặt vào | Ghi chú |
|---|---|---|
| Một lệnh tra cứu | `data/commands.json` (nhóm, nhóm con) và `data/vi.json` (mô tả tiếng Việt, từ khóa) | Lệnh phá hủy/ảnh hưởng dịch vụ đặt `d: true`; lệnh chỉ xem, không thay đổi gì đặt `r: true` |
| Một sự cố: triệu chứng, nguyên nhân, các bước xử lý | `data/cases.json` (`scope`: `pve` hoặc `ceph`, `topics`) | Ghi câu lỗi gốc vào `symptoms` để tìm được bằng cách dán lỗi |
| Quy trình thao tác từng bước (nâng cấp, chuyển đổi, cấu hình) | `data/cases.json` với `kind: runbook` | Có `goal` và `prereq` |
| Script tiện ích một file | mã nguồn trong `tools/`, thông tin trong `data/scripts.json` | |
| Bài viết dài: mô hình, cơ chế, triển khai, double check, lỗi thường gặp, tùy biến | `docs/guides/<id>.md` và khai báo trong `data/guides.json`; file đi kèm (script, dashboard, cấu hình) để trong `tools/<id>/` | Bắt đầu từ mẫu `docs/guides/_TEMPLATE.md`; mục lục tự tách từ heading `##` và `###` |
| Hướng dẫn chẩn đoán ban đầu theo mô tả tự nhiên | `data/triage.json` | Chỉ dùng lệnh chỉ đọc |

Giúp người khác tìm được bài mới:

- `tags` ghi cả cách nói tiếng Việt, thuật ngữ tiếng Anh và câu lỗi gốc người dùng hay gõ.
- `topics` (case, runbook, script, bài viết) chọn 1 đến 3 chủ đề trong `data/topics.json` để hiện đúng khi lọc theo chủ đề; nhóm lệnh mới khai báo chủ đề ở `branches` trong cùng file.
- Nhóm hoặc nhóm con mới: thêm tên tiếng Việt vào `data/labels_vi.json` (giữ tên gốc trong `commands.json` vì tên file `.md` sinh từ tên gốc).
- Từ đồng nghĩa dùng chung (ví dụ `khởi động lại` = `reboot` = `restart`) thêm vào `data/synonyms.json`, không cần chép vào từng mục.
- Thêm 1 đến 2 câu tìm mẫu vào `data/search_tests.json` (`top_case`, `top_command` hoặc `top_guide`) để build cảnh báo nếu sau này bài bị tụt khỏi kết quả.
- Không ghi khóa, mật khẩu hoặc token thật vào repo.

Sau khi sửa, chạy (kiểm thử tìm kiếm cần Node.js):

```bash
python3 scripts/build.py --repo KhacTamm27/proxmox-ceph-notes
```

Lệnh trên sinh lại README này, `docs/proxmox`, `docs/ceph`, `docs/cases`, `docs/runbooks`, `docs/scripts`, `docs/index.html` và `prototype/index.html`. Thư mục `docs/guides/` là bài viết tay, build chỉ đọc, không ghi đè.
