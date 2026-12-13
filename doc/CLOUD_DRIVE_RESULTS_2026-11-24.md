| Cloud | Nkosikazi → Mzansi | Mzansi → Nkosikazi | Nkosikazi → Themba | Themba → Nkosikazi |
| --- | --- | --- | --- | --- |
| OneDrive | 14.9 / 11.6 / 11.2 / 11.5 / 24.7 | failed | failed | 11.5 / 7.4 / 8.8 / 9.2 / 19.7 |
| Dropbox | 23.9 / 28.9 / 31.0 / 31.8 / 38.2 | failed | unavailable | unavailable |
| GoogleDrive | 32.0 / 36.4 / 30.1 / 30.3 / 35.2 | 15.7 / 14.9 / 15.3 / 15.4 / 21.3 | unavailable | unavailable |
| ICloudDrive | 31.0 / 28.9 / 39.3 / 43.1 / 27.0 | failed | unavailable | unavailable |

Cells show worst observed seconds for flag / delta / pit / large pit / change burst.
- OneDrive Mzansi → Nkosikazi: round 3 burst — Command '['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=6', '--', 'rsb@Mzansi', 'python3 -']' timed out after 30 seconds
- OneDrive Nkosikazi → Themba: round 2 burst — [Errno 5] Input/output error
- Dropbox Mzansi → Nkosikazi: round 1 flag — [Errno 1] Operation not permitted: '/Users/RSB/.CloudStorage/Dropbox/RAIkeep-measure-741fd156858c49859889e8128d30a244/Master.flag'
- Dropbox Nkosikazi → Themba: discovery — Themba: Dropbox is absent from this host's Cloud mapping
- Dropbox Themba → Nkosikazi: discovery — Themba: Dropbox is absent from this host's Cloud mapping
- GoogleDrive Nkosikazi → Themba: discovery — Themba: Configured root unavailable: /srv/ServerData/GDriveData
- GoogleDrive Themba → Nkosikazi: discovery — Themba: Configured root unavailable: /srv/ServerData/GDriveData
- ICloudDrive Mzansi → Nkosikazi: round 1 flag — Content missing or stale: Master.flag
- ICloudDrive Nkosikazi → Themba: discovery — Themba: ICloudDrive is absent from this host's Cloud mapping
- ICloudDrive Themba → Nkosikazi: discovery — Themba: ICloudDrive is absent from this host's Cloud mapping
Timing proposals require at least three complete rounds on every requested route.
