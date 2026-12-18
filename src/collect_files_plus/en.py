"""Terjemahan English. Kunci = teks Indonesia di kode (lihat i18n.py)."""

EN = {
    # ------------------------------------------------------------------ batch
    "otomatis (Render Queue, kalau kosong comp aktif, kalau tidak ada semua comp)":
        "automatic (Render Queue; if empty, the active comp; if none, all comps)",
    "comp di Render Queue": "comps in the Render Queue",
    "comp aktif saat project disimpan": "comp that was active when the project was saved",
    "semua comp": "all comps",
    "comp dengan nama tertentu": "comps with specific names",
    "menunggu": "waiting",
    "sedang diproses...": "processing...",
    "OK, ada catatan": "OK, with notes",
    "GAGAL": "FAILED",
    "dibatalkan": "cancelled",
    "%d footage hilang": "%d missing footage",
    "%d font tidak ketemu": "%d font(s) not found",
    "%d Adobe Fonts (aktifkan di CC)": "%d Adobe Fonts (activate in CC)",
    "%d efek plugin tidak ketemu": "%d plugin effect(s) not found",
    "%d plugin perkiraan tidak dicopy": "%d guessed plugin(s) not copied",
    "%d plugin perkiraan perlu dicek": "%d guessed plugin(s) to check",
    "%d error saat copy": "%d copy error(s)",
    "[CATATAN]": "[NOTES]",
    "[GAGAL]": "[FAILED]",
    "[DIBATALKAN]": "[CANCELLED]",
    "Detail tiap project ada di file _report.txt di folder hasilnya masing-masing.":
        "Details for each project are in the _report.txt file in its own output folder.",
    "semua comp (%d)": "all comps (%d)",
    "comp aktif": "active comp",
    "%s (dari %d project)": "%s (of %d projects)",
    "Collect Files Plus %s - ringkasan batch": "Collect Files Plus %s - batch summary",
    "Tanggal : %s": "Date    : %s",
    "Folder  : %s": "Folder  : %s",
    "Comp    : %s": "Comps   : %s",
    "Hasil   : %s": "Result  : %s",
    "Render Queue kosong.": "The Render Queue is empty.",
    "Tidak ada comp aktif yang tersimpan di project ini.": "This project has no saved active comp.",
    "GAGAL: %s": "FAILED: %s",
    "             asal    : %s": "             source  : %s",
    "Comp tidak ditemukan: %s": "Comp not found: %s",
    "%d ada catatan": "%d with notes",
    "%d gagal": "%d failed",
    "%d tidak diproses": "%d not processed",
    "Membaca project...": "Reading project...",
    "project hasil gagal dicek (%s); file sudah dicopy, pakai .aep di (Backup)":
        "the collected project failed verification (%s); files were copied, use the .aep in (Backup)",
    "             comp    : %s": "             comps   : %s",
    "             hasil   : %s": "             output  : %s",
    "             catatan : %s": "             notes   : %s",
    "tidak diketahui": "unknown",
    "=== PERLU DICEK ===": "=== NEEDS CHECKING ===",
    "=== SEMUA PROJECT ===": "=== ALL PROJECTS ===",
    "Semua project berhasil di-collect tanpa catatan.": "Every project was collected without notes.",
    "comp": "comps",
    "Render Queue": "Render Queue",

    # -------------------------------------------------------------------- cli
    "CATATAN": "NOTES",
    "DIBATALKAN": "CANCELLED",
    "NAMA": "NAME",
    "comp utama (boleh diulang). Precomp di dalamnya ikut dibaca.":
        "main comp (repeatable). Precomps inside it are read too.",
    "comp yang ada di Render Queue": "comps in the Render Queue",
    "semua comp di project": "all comps in the project",
    "jangan collect footage": "don't collect footage",
    "jangan collect font": "don't collect fonts",
    "jangan collect plugin": "don't collect plugins",
    "ikutkan efek yang ikon fx-nya mati": "include effects whose fx switch is off",
    "ikut copy file pendukung plugin (DLL/data di folder yang sama, tanpa plugin lain)":
        "also copy plugin support files (DLLs/data in the same folder, without other plugins)",
    "buang comp & footage yang tidak dipakai dari project hasil (Reduce Project)":
        "remove unused comps & footage from the collected project (Reduce Project)",
    "ikut copy animation preset (.ffx) yang namanya sama dengan efek yang di-rename":
        "also copy animation presets (.ffx) named like renamed effects",
    "ikut copy plugin yang hanya ditemukan lewat perkiraan": "also copy plugins that were only found by guessing",
    "Kumpulkan footage, font, dan plugin dari project After Effects tanpa membuka AE.":
        "Collect footage, fonts and plugins from After Effects projects without opening AE.",
    "bahasa output: id (Indonesia), en (English), atau ja (Jepang)":
        "output language: id (Indonesian), en (English) or ja (Japanese)",
    "daftar comp di project": "list the comps in a project",
    "analisa saja, tidak menyalin apa pun": "analyze only, copy nothing",
    "collect ke folder tujuan (bisa banyak project sekaligus)":
        "collect into a destination folder (several projects at once is fine)",
    "folder tujuan": "destination folder",
    "buka jendela aplikasi": "open the app window",
    "Selesai: %s": "Done: %s",
    "Tidak ada file .aep yang ditemukan.": "No .aep files found.",
    "Collect %d project ke %s": "Collecting %d project(s) to %s",
    "file .aep, boleh lebih dari satu; folder = semua .aep di dalamnya":
        ".aep file(s), more than one is fine; a folder = every .aep inside it",
    "file .aep": ".aep file",
    "File tidak ditemukan: %s": "File not found: %s",
    "Laporan: %s": "Report: %s",
    "PERHATIAN: %s": "WARNING: %s",
    "Tidak ditemukan: %s": "Not found: %s",
    "Ringkasan: %s": "Summary: %s",
    "aktif": "active",
    "precomp di %d comp": "precomp in %d comp(s)",

    # -------------------------------------------------------------- collector
    "Membaca efek...": "Reading effects...",
    "Menulis laporan...": "Writing report...",
    "Membaca daftar font...": "Reading the font list...",
    "Membaca footage...": "Reading footage...",
    "Mencari animation preset (.ffx)...": "Looking for animation presets (.ffx)...",
    "Menyimpan project hasil collect...": "Saving the collected project...",
    "%d footage tidak menunjuk ke file hasil copy (contoh: %s)":
        "%d footage item(s) do not point to the copied files (e.g. %s)",
    "Pencarian plugin dimatikan.": "Plugin search was turned off.",
    "file tidak ada": "file does not exist",
    "Project hasil tidak bisa dibaca ulang: %s": "The collected project could not be read back: %s",
    "PresetEffects_dari_project.xml": "PresetEffects_from_project.xml",
    "<!-- Collect Files Plus: definisi efek dari PresetEffects.xml yang dipakai project ini.":
        "<!-- Collect Files Plus: effect definitions from PresetEffects.xml used by this project.",
    '     Efek dengan match name berawalan "Pseudo/" sudah tersimpan di dalam project,':
        '     Effects whose match name starts with "Pseudo/" are already stored inside the project,',
    "     jadi biasanya tidak perlu dipasang. Efek lainnya: salin blok <Effect> di bawah":
        "     so they usually don't need installing. Other effects: copy the <Effect> blocks below",
    "     ke PresetEffects.xml di komputer tujuan (sebelum tag </Effects> terakhir),":
        "     into PresetEffects.xml on the target computer (before the last </Effects> tag),",
    "     lalu restart After Effects. -->": "     then restart After Effects. -->",
    "Gagal menyimpan project: %s": "Could not save the project: %s",
    "daftar_efek": "effect_list",
    "Reduce Project gagal: %s": "Reduce Project failed: %s",
    "     Asal: %s": "     Source: %s",
    "Reduce Project...": "Reduce Project...",
    "Footage %d/%d: %s": "Footage %d/%d: %s",
    "Footage %d/%d: %s (frame %d/%d)": "Footage %d/%d: %s (frame %d/%d)",
    "Font: %s": "Font: %s",
    "Plugin: %s": "Plugin: %s",

    # ------------------------------------------------------------------ fonts
    "Membaca font %d/%d: %s": "Reading font %d/%d: %s",

    # -------------------------------------------------------------------- gui
    "Pilih file .aep untuk mulai.": "Choose an .aep file to start.",
    "Keterangan": "Info",
    "Yang dikumpulkan": "What to collect",
    "File plugin": "Plugin file",
    "Efek yang dipakai": "Effects used",
    "Ukuran": "Size",
    "Cara ketemu": "Found via",
    "File": "File",
    "Status": "Status",
    "Item": "Item",
    "Efek": "Effect",
    "Nama di layer": "Name on layer",
    "Match name": "Match name",
    "Jenis": "Type",
    "Dipakai": "Used",
    "Project": "Project",
    "Comp": "Comp",
    "Hasil": "Result",
    "Analisa semua": "Analyze all",
    "Collect semua": "Collect all",
    "Tambahkan project ke daftar, lalu klik Analisa semua atau Collect semua.":
        "Add projects to the list, then click Analyze all or Collect all.",
    "Lihat detail analisa": "Show analysis details",
    "Analisa batch selesai: %s": "Batch analysis finished: %s",
    "Analisa selesai: %s. Klik kanan sebuah project untuk melihat detailnya.":
        "Analysis finished: %s. Right-click a project to see the details.",
    "%d footage, %d font, %d plugin (%s)": "%d footage, %d font(s), %d plugin(s) (%s)",
    "Analisa": "Analyze",
    "Batal": "Cancel",
    "Buka folder hasil": "Open output folder",
    "Pilih project After Effects": "Choose an After Effects project",
    "Pilih folder tujuan": "Choose the destination folder",
    "File .aep tidak ditemukan.": "The .aep file was not found.",
    "Buka file .aep dulu.": "Open an .aep file first.",
    'Centang minimal satu comp di tab "1. Comp & opsi".': 'Tick at least one comp in the "1. Comps & options" tab.',
    "Pilih folder tujuan dulu.": "Choose a destination folder first.",
    "Tunggu proses yang sedang berjalan selesai dulu.": "Wait for the running task to finish first.",
    "Bahasa diganti ke %s.": "Language changed to %s.",
    "Yang di-drop bukan file .aep atau folder.": "What you dropped is not an .aep file or a folder.",
    "Pilih project After Effects (boleh banyak)": "Choose After Effects projects (several is fine)",
    "Pilih folder berisi project .aep": "Choose a folder containing .aep projects",
    'Daftar batch masih kosong. Klik "Tambah file .aep..." atau drag file .aep ke jendela ini.':
        'The batch list is empty. Click "Add .aep files..." or drag .aep files onto this window.',
    "Membaca %s ...": "Reading %s ...",
    "akan dicopy": "will be copied",
    "HILANG": "MISSING",
    "Render Queue di project ini kosong.": "The Render Queue in this project is empty.",
    "%d project ditambahkan ke daftar batch (total %d).": "%d project(s) added to the batch list (total %d).",
    "Collect Files Plus sudah dihapus dari menu Send to.": "Collect Files Plus was removed from the Send to menu.",
    "Terpasang.\n\nCara pakai: di Explorer pilih satu atau banyak file .aep (atau folder), klik kanan > Send to > "
    "Collect Files Plus.\nWindows 11: klik \"Show more options\" dulu untuk melihat Send to.\n\nKalau folder aplikasi "
    "ini dipindah, pasang ulang dari sini.":
        "Added.\n\nHow to use: in Explorer select one or more .aep files (or folders), right-click > Send to > "
        "Collect Files Plus.\nWindows 11: click \"Show more options\" first to see Send to.\n\nIf you move this "
        "app's folder, add it again from here.",
    "Proses masih berjalan. Hentikan dan tutup?": "A task is still running. Stop it and close?",
    "Project terbaca: %d comp. Centang comp utama, lalu klik Analisa.":
        "Project loaded: %d comps. Tick the main comps, then click Analyze.",
    "Membuka %s": "Opening %s",
    "Analisa selesai. Cek tab Plugin/Font/Footage, lalu klik Collect.":
        "Analysis done. Check the Plugins/Fonts/Footage tabs, then click Collect.",
    "Pilihan awal: %s.": "Initial selection: %s.",
    "  (+%d efek lain di file ini)": "  (+%d other effect(s) in this file)",
    "TIDAK KETEMU: ": "NOT FOUND: ",
    "Adobe Fonts (aktifkan di CC)": "Adobe Fonts (activate in CC)",
    "tidak terinstall di sini": "not installed here",
    " (sequence %d frame)": " (sequence, %d frames)",
    "dimatikan (dilewati)": "switched off (skipped)",
    "Analisa: %d efek (%d plugin pihak ketiga), %d file plugin, %d font, %d footage.":
        "Analysis: %d effects (%d third-party plugin), %d plugin files, %d fonts, %d footage.",
    "Pilih...": "Browse...",
    "Folder tujuan": "Destination folder",
    "Comp aktif": "Active comp",
    "Semua": "All",
    "Kosongkan": "Clear",
    "Centang semua": "Tick all",
    "Hapus semua centang": "Untick all",
    "Tambah file .aep...": "Add .aep files...",
    "Tambah folder...": "Add folder...",
    "Hapus yang dipilih": "Remove selected",
    "Project After Effects": "After Effects project",
    "Semua file": "All files",
    "%d project": "%d project(s)",
    "Gagal: %s": "Failed: %s",
    "Batch selesai: %s\n\nFolder tujuan: %s": "Batch finished: %s\n\nDestination folder: %s",
    "\nRingkasan: %s": "\nSummary: %s",
    "Batch selesai: %s": "Batch finished: %s",
    "\n\nBuka folder tujuan?": "\n\nOpen the destination folder?",
    "Selesai.\n\nHasil: %s": "Done.\n\nOutput: %s",
    "\n\nPERHATIAN: %s\nPakai project di folder (Backup).": "\n\nWARNING: %s\nUse the project in the (Backup) folder.",
    "\n\n%d error, lihat laporan.": "\n\n%d error(s), see the report.",
    "\n\nBuka folder hasil?": "\n\nOpen the output folder?",
    "Dibatalkan.": "Cancelled.",
    "GAGAL %s: %s": "FAILED %s: %s",
    "File .aep tidak bisa dibaca:\n%s\n\nKalau project dibuat dengan versi After Effects yang sangat baru, coba "
    "pakai script JSX (folder jsx) dari dalam After Effects.":
        "The .aep file could not be read:\n%s\n\nIf the project was made with a very new version of After Effects, "
        "try the JSX script (jsx folder) from inside After Effects.",
    "Terjadi error:\n%s\n\nDetail ada di tab Log.": "An error occurred:\n%s\n\nDetails are in the Log tab.",
    "Log": "Log",
    "Collect": "Collect",
    "Error.": "Error.",
    "Buka project...": "Open project...",
    "Tambah project ke Batch...": "Add projects to Batch...",
    "Tambah folder ke Batch...": "Add folder to Batch...",
    "Buka laporan terakhir": "Open last report",
    "Keluar": "Exit",
    "Pengaturan": "Settings",
    "Tema": "Theme",
    "Ikuti Windows": "Follow Windows",
    "Ikuti sistem": "Follow system",
    "Terang": "Light",
    "Gelap": "Dark",
    "Cek update saat aplikasi dibuka": "Check for updates when the app opens",
    'Menu klik kanan "Send to" di Explorer': 'Right-click "Send to" menu in Explorer',
    "Bantuan": "Help",
    "Cara pakai": "How to use",
    "Cek update...": "Check for updates...",
    "Halaman GitHub": "GitHub page",
    "Tentang Collect Files Plus": "About Collect Files Plus",
    "Belum ada laporan. Jalankan Collect dulu.": "No report yet. Run Collect first.",
    "Collect Files Plus %s\n\nKumpulkan footage, font, dan plugin yang dipakai project After Effects tanpa membuka "
    "After Effects.\n\nLisensi MIT\n%s":
        "Collect Files Plus %s\n\nCollects the footage, fonts and plugins an After Effects project uses, without "
        "opening After Effects.\n\nMIT License\n%s",
    "Buka laporan": "Open report",
    "Hapus dari daftar": "Remove from list",

    # ---------------------------------------------------------------- dialogs
    "Ya": "Yes",
    "Tidak": "No",

    # ---------------------------------------------------------------- plugins
    "data PiPL": "PiPL data",
    "data PiPL (nama efek sama dengan match name)": "PiPL data (effect name equals the match name)",
    "data PiPL (nama efek mirip, bukan persis)": "PiPL data (similar effect name, not exact)",
    "isi file (data PiPL tidak terbaca, plugin mungkin dikompres)":
        "file contents (PiPL data unreadable, plugin may be packed)",
    "teks di isi file (cocok lemah)": "text inside the file (weak match)",
    "nama file sama dengan nama efek": "file name equals the effect name",
    "nama file mirip nama efek": "file name similar to the effect name",
    "Mendata plugin di %s": "Listing plugins in %s",
    "Lainnya": "Other",
    "Membaca plugin %d/%d: %s": "Reading plugin %d/%d: %s",
    "Pencarian cadangan: %s": "Fallback search: %s",

    # ----------------------------------------------------------------- report
    "Plugin pihak ketiga": "Third-party plugin",
    "Bawaan After Effects": "Built into After Effects",
    "Pseudo effect": "Pseudo effect",
    "PresetEffects.xml": "PresetEffects.xml",
    "bawaan AE": "built into AE",
    "tersimpan di project": "stored in the project",
    "definisi XML diekspor": "XML definition exported",
    "[GAGAL COPY]": "[COPY FAILED]",
    "gagal copy": "copy failed",
    "[DIPILIH]": "[SELECTED]",
    "dicopy": "copied",
    "[OK, CEK MANUAL]": "[OK, CHECK MANUALLY]",
    "dicopy (cek manual)": "copied (check manually)",
    "[TIDAK DICOPY]": "[NOT COPIED]",
    "tidak dicopy (centang dihapus)": "not copied (unticked)",
    "[PERKIRAAN, TIDAK DICOPY]": "[GUESS, NOT COPIED]",
    "perkiraan, tidak dicopy": "guess, not copied",
    "[TIDAK KETEMU]": "[NOT FOUND]",
    "file plugin tidak ketemu": "plugin file not found",
    "Collect Files Plus - laporan": "Collect Files Plus - report",
    "=== EFEK & PLUGIN ===": "=== EFFECTS & PLUGINS ===",
    "Yang dicopy hanya FILE plugin yang berisi efek di atas, bukan seluruh folder plugin.":
        "Only the plugin FILES containing the effects above are copied, not whole plugin folders.",
    "Daftar lengkap per comp & layer ada di file *_daftar_efek.csv.":
        "The full list per comp & layer is in the *_effect_list.csv file.",
    "--- PLUGIN PIHAK KETIGA ---": "--- THIRD-PARTY PLUGINS ---",
    "--- FILE PLUGIN YANG DICOPY ---": "--- PLUGIN FILES COPIED ---",
    "--- EFEK BAWAAN AFTER EFFECTS (tidak perlu dicopy) ---": "--- BUILT-IN AFTER EFFECTS EFFECTS (no copy needed) ---",
    "=== CARA PAKAI DI KOMPUTER LAIN ===": "=== HOW TO USE ON ANOTHER COMPUTER ===",
    "1. Font: install semua file di (Fonts) sebelum membuka project.":
        "1. Fonts: install every file in (Fonts) before opening the project.",
    "   Windows: pilih semua > klik kanan > Install for all users.  Mac: buka dengan Font Book.":
        "   Windows: select all > right-click > Install for all users.  Mac: open with Font Book.",
    "   Font [ADOBE FONTS] cukup diaktifkan dari aplikasi Creative Cloud.":
        "   [ADOBE FONTS] fonts only need activating in the Creative Cloud app.",
    "2. Plugin: tutup After Effects dulu, lalu copy isi:": "2. Plugins: close After Effects first, then copy the contents of:",
    "   (Plugins)/AE Plug-ins  ->  Windows: C:\\Program Files\\Adobe\\Adobe After Effects <versi>\\Support Files\\Plug-ins":
        "   (Plugins)/AE Plug-ins  ->  Windows: C:\\Program Files\\Adobe\\Adobe After Effects <version>\\Support Files\\Plug-ins",
    "                              Mac: /Applications/Adobe After Effects <versi>/Plug-ins":
        "                              Mac: /Applications/Adobe After Effects <version>/Plug-ins",
    '   (Plugins)/Lainnya      ->  lokasi aslinya tercatat di laporan (baris "file plugin").':
        '   (Plugins)/Other        ->  the original location is in the report ("plugin file" lines).',
    "   Lewati plugin yang sudah terinstall supaya tidak dobel.": "   Skip plugins that are already installed to avoid duplicates.",
    "   .aex hanya jalan di Windows, .plugin hanya jalan di Mac.": "   .aex only works on Windows, .plugin only works on Mac.",
    "   Plugin berbayar (Boris FX, Red Giant/Maxon, Video Copilot, dll.) tetap butuh installer +":
        "   Paid plugins (Boris FX, Red Giant/Maxon, Video Copilot, etc.) still need the official installer +",
    "   lisensi resmi di komputer tujuan; file .aex-nya saja biasanya tidak cukup.":
        "   license on the target computer; the .aex file alone is usually not enough.",
    "3. (PresetEffects): ikuti petunjuk di dalam file XML-nya.": "3. (PresetEffects): follow the instructions inside the XML file.",
    "4. (Presets): copy file .ffx ke Documents\\Adobe\\After Effects <versi>\\User Presets.":
        "4. (Presets): copy the .ffx files to Documents\\Adobe\\After Effects <version>\\User Presets.",
    "5. Buka file .aep di folder ini. Path footage sudah diarahkan ke folder (Footage);":
        "5. Open the .aep file in this folder. Footage paths already point to the (Footage) folder;",
    "   kalau folder hasil dipindah, AE tetap bisa menemukannya lewat path relatif.":
        "   if you move this folder, AE still finds the footage through relative paths.",
    "ya": "yes",
    "tidak": "no",
    "semua comp di project (%d comp)": "all comps in the project (%d in total)",
    "Project asal : %s": "Project      : %s",
    "Comp dibaca  : %s": "Comps read   : %s",
    "Tanggal      : %s": "Date         : %s",
    "Versi        : Collect Files Plus %s (py_aep %s)": "Version      : Collect Files Plus %s (py_aep %s)",
    "Terbaca          : %d pemakaian efek, %d jenis efek%s.": "Read             : %d effect uses, %d effect types%s.",
    "Efek plugin pihak ketiga: %d  |  Bawaan AE: %d  |  Pseudo effect: %d  |  PresetEffects.xml: %d":
        "Third-party plugin effects: %d  |  Built-in AE: %d  |  Pseudo effects: %d  |  PresetEffects.xml: %d",
    "Tidak ada.": "None.",
    "--- EFEK DARI PresetEffects.xml ---": "--- EFFECTS FROM PresetEffects.xml ---",
    "Definisinya diekspor ke (PresetEffects)/PresetEffects_dari_project.xml.":
        "Their definitions were exported to (PresetEffects)/PresetEffects_from_project.xml.",
    "--- PSEUDO EFFECT (sudah tersimpan di dalam project, tidak perlu dicopy) ---":
        "--- PSEUDO EFFECTS (already stored inside the project, no copy needed) ---",
    "--- EFEK YANG DIMATIKAN (ikon fx mati, tidak dikumpulkan) ---":
        "--- SWITCHED-OFF EFFECTS (fx off, not collected) ---",
    "Kalau plugin efek ini tidak ada di komputer tujuan, AE tetap memberi peringatan":
        "If these plugins are missing on the target computer, AE still shows a",
    '"missing" saat project dibuka, tapi hasil render tidak berubah.':
        '"missing" warning when the project opens, but the render does not change.',
    "--- ANIMATION PRESET (.ffx) YANG NAMANYA COCOK ---": "--- ANIMATION PRESETS (.ffx) WITH MATCHING NAMES ---",
    "Total: %d efek plugin pihak ketiga dipakai -> %d file plugin dicopy%s, %d tidak ketemu.":
        "Total: %d third-party plugin effects used -> %d plugin files copied%s, %d not found.",
    "Layer": "Layer",
    "Nama efek di layer": "Effect name on layer",
    "Nama efek asli": "Original effect name",
    "Efek aktif": "Effect on",
    "  (+%d precomp di dalamnya)": "  (+%d precomps inside)",
    "Folder hasil : %s": "Output folder: %s",
    "!!! Pakai project di folder (Backup) lalu relink footage ke folder (Footage).":
        "!!! Use the project in the (Backup) folder and relink the footage to the (Footage) folder.",
    "Tidak ada footage file.": "No file footage.",
    "Total: %d file/sequence (%s), %d hilang, %d gagal.": "Total: %d files/sequences (%s), %d missing, %d failed.",
    "Tidak ada font yang dipakai.": "No fonts are used.",
    "Total: %d font dipakai, %d ada file-nya.": "Total: %d font(s) used, %d with font files.",
    "     nama di layer : %s": "     name on layer : %s",
    "     dipakai %dx    : %s": "     used %dx       : %s",
    "     catatan       : plugin ini tidak ada di komputer ini, atau file-nya di luar folder plugin yang dimuat AE":
        "     note          : this plugin is not on this computer, or its file is outside the plug-in folders AE loads",
    "     efek dipakai  : %s": "     effects used  : %s",
    "- %s  %dx  | nama di layer: %s": "- %s  %dx  | name on layer: %s",
    "Tidak ada preset yang namanya cocok dengan efek yang di-rename.":
        "No presets have names matching the renamed effects.",
    "!!! PERHATIAN: %s": "!!! WARNING: %s",
    "Reduce Project: %d item yang tidak dipakai dibuang dari project hasil.":
        "Reduce Project: %d unused items removed from the collected project.",
    "  (sequence, %d frame)": "  (sequence, %d frames)",
    "  (+%d file pendukung model 3D)": "  (+%d 3D model support files)",
    "  (disimpan sebagai %s)": "  (saved as %s)",
    "     kategori      : %s": "     category      : %s",
    "     file plugin   : %s": "     plugin file   : %s",
    "     catatan       : file ini ada di folder plugin After Effects sendiri":
        "     note          : this file is in After Effects' own plug-ins folder",
    "     catatan       : file ini juga berisi %d efek lain yang tidak dipakai (satu file, tidak bisa dipisah)":
        "     note          : this file also contains %d other unused effect(s) (one file, cannot be split)",
    "     file pendukung: %d file/folder ikut dicopy": "     support files : %d file(s)/folder(s) copied too",
    "[DIMATIKAN] %s  (%s)": "[SWITCHED OFF] %s  (%s)",
    "     di            : %s": "     in            : %s",
    '- %s  (cocok dengan efek "%s")': '- %s  (matches effect "%s")',
    "dimatikan, tidak dikumpulkan": "switched off, not collected",
    "Project hasil collect: %s (sudah di-relink ke folder (Footage)).":
        "Collected project: %s (relinked to the (Footage) folder).",
    "Cadangan project asli (belum diubah): (Backup)/%s": "Backup of the original project (unchanged): (Backup)/%s",
    "[HILANG]  %s  ->  %s": "[MISSING] %s  ->  %s",
    "[GAGAL]  ": "[FAILED] ",
    "  (%d pemakaian efek yang dimatikan dilewati)": "  (%d switched-off effect uses skipped)",
    "     cara ketemu   : %s -> pastikan file ini memang plugin-nya":
        "     found via     : %s -> make sure this file really is the plugin",
    "     dicopy ke     : (Plugins)/%s": "     copied to     : (Plugins)/%s",
    ", %d tidak dicentang": ", %d unticked",
    "[GAGAL]   %s  ->  %s  (%s)": "[FAILED]  %s  ->  %s  (%s)",
    "[ADOBE FONTS] %s  -> aktifkan lewat Creative Cloud di komputer tujuan":
        "[ADOBE FONTS] %s  -> activate it through Creative Cloud on the target computer",
    "[TIDAK KETEMU] %s  -> tidak terinstall di komputer ini (atau dari Adobe Fonts)":
        "[NOT FOUND] %s  -> not installed on this computer (or it is from Adobe Fonts)",
    "     catatan       : %s": "     note          : %s",
    "  (definisi ikut diekspor)": "  (definition exported too)",
    "tidak dicopy karena centangnya dihapus": "not copied because it was unticked",
    "tidak dicopy otomatis karena hanya perkiraan; centang di daftar kalau memang benar":
        "not copied automatically because it is only a guess; tick it in the list if it is right",
    "RINCIAN": "DETAILS",
    "=== RINGKASAN ===": "=== SUMMARY ===",
    "[OK] = beres   [!] = perlu dicek   [i] = info": "[OK] = done   [!] = check this   [i] = information",
    "=== FOOTAGE ===": "=== FOOTAGE ===",
    "=== FONT ===": "=== FONTS ===",
    "Tidak ada yang perlu dicek.": "Nothing needs checking.",
    "%d error saat collect, lihat [ERROR] di bagian RINCIAN.": "%d error(s) while collecting, see [ERROR] under DETAILS.",
    "Project: %s (salinan project asli, tidak ada yang perlu diubah).":
        "Project: %s (a copy of the original project; nothing needed changing).",
    "Footage: tidak ada file footage.": "Footage: no file footage.",
    "Footage: %d file/sequence dicopy ke (Footage), total %s.":
        "Footage: %d files/sequences copied to (Footage), %s in total.",
    "Footage: %d file/sequence akan dicopy, total %s.": "Footage: %d files/sequences will be copied, %s in total.",
    "Footage: %d file hilang (tidak ada di komputer ini).": "Footage: %d file(s) missing (not on this computer).",
    "Cari file aslinya, lalu relink di After Effects. Daftarnya: [HILANG] di bagian FOOTAGE.":
        "Find the original files, then relink them in After Effects. List: [MISSING] under FOOTAGE.",
    "Footage: %d file gagal dicopy.": "Footage: %d file(s) could not be copied.",
    "Lihat [GAGAL] di bagian FOOTAGE.": "See [FAILED] under FOOTAGE.",
    "Font: tidak ada font yang dipakai.": "Fonts: no fonts are used.",
    "Font: %d font dicopy ke (Fonts).": "Fonts: %d font(s) copied to (Fonts).",
    "Font: %d font akan dicopy.": "Fonts: %d font(s) will be copied.",
    "Font: %d font tidak ketemu di komputer ini.": "Fonts: %d font(s) not found on this computer.",
    "Install font itu di komputer tujuan. Daftarnya: [TIDAK KETEMU] di bagian FONT.":
        "Install those fonts on the target computer. List: [NOT FOUND] under FONTS.",
    "Font: %d Adobe Fonts tidak dicopy.": "Fonts: %d Adobe Fonts not copied.",
    "Aktifkan lewat aplikasi Creative Cloud di komputer tujuan.":
        "Activate them in the Creative Cloud app on the target computer.",
    "Font: %d font gagal dicopy.": "Fonts: %d font(s) could not be copied.",
    "Plugin: tidak ada efek plugin pihak ketiga yang dipakai.": "Plugins: no third-party plugin effects are used.",
    "Plugin: %d file plugin dicopy ke (Plugins), untuk %d efek.":
        "Plugins: %d plugin file(s) copied to (Plugins), for %d effect(s).",
    "Plugin: %d file plugin akan dicopy, untuk %d efek.": "Plugins: %d plugin file(s) will be copied, for %d effect(s).",
    "Plugin: %d efek plugin tidak ketemu di komputer ini.": "Plugins: %d plugin effect(s) not found on this computer.",
    "Install plugin itu di komputer tujuan. Daftarnya: [TIDAK KETEMU] di bagian EFEK & PLUGIN.":
        "Install those plugins on the target computer. List: [NOT FOUND] under EFFECTS & PLUGINS.",
    "Plugin: %d file plugin perkiraan tidak dicopy.": "Plugins: %d guessed plugin file(s) not copied.",
    "Cek [PERKIRAAN, TIDAK DICOPY] di bagian EFEK & PLUGIN; centang di aplikasi kalau memang benar.":
        "Check [GUESS, NOT COPIED] under EFFECTS & PLUGINS; tick them in the app if they are right.",
    "Plugin: %d efek perlu dicek manual.": "Plugins: %d effect(s) need a manual check.",
    "Lihat [OK, CEK MANUAL] di bagian EFEK & PLUGIN.": "See [OK, CHECK MANUALLY] under EFFECTS & PLUGINS.",
    "Plugin: %d file plugin tidak dicopy karena centangnya dihapus.":
        "Plugins: %d plugin file(s) not copied because they were unticked.",
    "Plugin: %d file plugin gagal dicopy.": "Plugins: %d plugin file(s) could not be copied.",
    "Plugin berbayar tetap butuh installer + lisensi resmi di komputer tujuan.":
        "Paid plugins still need their official installer + license on the target computer.",

    # ----------------------------------------------------------------- sendto
    "Folder SendTo tidak ditemukan (APPDATA kosong).": "SendTo folder not found (APPDATA is empty).",
    "Gagal membuat shortcut Send to. %s": "Could not create the Send to shortcut. %s",

    # ---------------------------------------------------------------- updater
    "cek versi terbaru di GitHub": "check GitHub for the latest version",
    "Versi ini     : %s": "This version  : %s",
    "Belum ada rilis di GitHub.": "There are no releases on GitHub yet.",
    "Versi terbaru : %s": "Latest version: %s",
    'Di aplikasi (jendela), klik "Update sekarang" untuk memasang otomatis.':
        'In the app window, click "Update now" to install it automatically.',
    "Download      : %s": "Download      : %s",
    "Kamu sudah memakai versi terbaru (%s).": "You already have the latest version (%s).",
    "Tidak bisa mengecek update:\n%s": "Could not check for updates:\n%s",
    "Menyiapkan update...": "Preparing the update...",
    "Update sekarang": "Update now",
    "Mengecek update...": "Checking for updates...",
    "Versi baru %s tersedia (kamu memakai %s).": "New version %s is available (you have %s).",
    "Download": "Download",
    "Download dan pasang versi %s sekarang?\n\nAplikasi akan ditutup lalu dibuka lagi otomatis.":
        "Download and install version %s now?\n\nThe app will close and reopen automatically.",
    "Download dan pasang versi %s sekarang?\n\nInstaller akan berjalan dan Windows mungkin meminta izin (UAC). "
    "Aplikasi dibuka lagi setelah selesai.":
        "Download and install version %s now?\n\nThe installer will run and Windows may ask for permission (UAC). "
        "The app reopens when it is done.",
    "Update berhasil. Sekarang memakai versi %s.": "Update complete. You are now on version %s.",
    "Update gagal, versi lama tetap dipakai.\nCatatan: %s": "The update failed; the old version is still in use.\nLog: %s",
    "Lihat perubahan": "What's new",
    "Tutup": "Close",
    "Mengunduh update: %s dari %s": "Downloading update: %s of %s",
    "Gagal memulai update: %s": "Could not start the update: %s",
    "Isi update tidak lengkap (CollectFilesPlus.exe tidak ada).": "The update is incomplete (CollectFilesPlus.exe is missing).",
    "Rilis ini tidak punya file untuk sistem ini.": "This release has no file for this system.",
    "File update rusak (checksum tidak cocok). Coba lagi.": "The update file is damaged (checksum mismatch). Try again.",
    "Isi file update tidak valid.": "The update file contents are invalid.",
    # --- 1.3.0: tampilan ringkas
    "Comp & opsi": "Comps & options",
    "Plugin": "Plugins",
    "Font": "Fonts",
    "Footage": "Footage",
    "Semua efek": "All effects",
    "Batch": "Batch",
    "Opsi": "Options",
    "Pilih:": "Select:",
    "Kecocokan": "Match",
    "Pasti": "Sure",
    "Perkiraan": "Guess",
    "Reduce Project": "Reduce Project",
    "Lewati efek yang dimatikan": "Skip effects that are off",
    "File pendukung plugin": "Plugin support files",
    "Preset animasi (.ffx)": "Animation presets (.ffx)",
    "Belum ada hasil. Klik Analisa.": "Nothing here yet. Click Analyze.",
    "Tidak ada plugin pihak ketiga.": "No third-party plugins.",
    "Tidak ada font.": "No fonts.",
    "Tidak ada footage.": "No footage.",
    "Tidak ada efek.": "No effects.",
    'Tidak dicek: opsi "%s" dimatikan.': 'Not checked: the "%s" option is off.',
    "%d/%d dicentang · %s": "%d/%d ticked · %s",
    "Project ini tidak punya comp.": "This project has no comps.",
    'Drag file .aep ke sini\natau klik "Pilih..." di atas':
        'Drag an .aep file here\nor click "Browse..." above',
    'Drag file .aep atau folder ke sini\natau klik "Tambah file .aep..."':
        'Drag .aep files or folders here\nor click "Add .aep files..."',
    "Copy footage yang dipakai ke (Footage) dengan folder yang sama seperti di panel Project, lalu relink project.":
        "Copy the footage the project uses into (Footage), in the same folders as in the Project panel, "
        "and relink the project.",
    "Copy file font yang dipakai text layer. Adobe Fonts tidak dicopy: aktifkan di Creative Cloud.":
        "Copy the font files used by text layers. Adobe Fonts are not copied: activate them in Creative Cloud.",
    "Copy file plugin pihak ketiga, hanya yang efeknya dipakai project.":
        "Copy third-party plugin files, only those whose effects the project uses.",
    "Buang comp dan footage yang tidak dipakai comp yang dicentang (seperti File > Reduce Project di After Effects).":
        "Remove the comps and footage the ticked comps do not use (like File > Reduce Project in After Effects).",
    "Efek dengan ikon fx mati tidak dihitung, jadi pluginnya tidak ikut dicopy.":
        "Effects with the fx switch off are ignored, so their plugins are not copied.",
    "Ikut copy DLL dan file data di folder yang sama dengan file plugin.":
        "Also copy the DLLs and data files in the same folder as the plugin file.",
    "Ikut copy animation preset (.ffx) yang namanya sama dengan efek yang di-rename.":
        "Also copy animation presets (.ffx) named like renamed effects.",
    # --- 1.3.0: mode batch + pilih comp per project
    "Satu project": "Single project",
    "Banyak project (batch)": "Many projects (batch)",
    "Pilih comp:": "Select comps:",
    "Hapus semua": "Remove all",
    "gagal dibaca": "could not be read",
    "tidak ada (dilewati)": "none (skipped)",
    "membaca comp...": "reading comps...",
    "%d dari %d comp": "%d of %d comps",
    "Belum ada comp yang dicentang.": "No comps are ticked.",
    "Pilihan tidak diubah di %d project: tidak ada comp yang cocok.":
        "Selection unchanged in %d project(s): no matching comp.",
    "dilewati: tidak ada comp yang dicentang": "skipped: no comps ticked",
    "[DILEWATI]": "[SKIPPED]",
    "%d dilewati": "%d skipped",
    "Comp yang dicentang tidak ada lagi di project ini.":
        "The ticked comps are no longer in this project.",
    "Comp yang dicentang otomatis saat project dibuka: comp di Render Queue. Kalau kosong, comp yang aktif saat project disimpan. Kalau tidak ada, semua comp.":
        "Ticked automatically when a project is opened: the comps in the Render Queue. If it is empty, the comp that was active when the project was saved. If there is none, all comps.",
    # --- 1.4.0: opsi File laporan
    "File laporan": "Report files",
    "Tulis _report.txt dan daftar efek (.csv) di folder hasil, juga ringkasan batch. Laporan berisi langkah "
    "memasang font dan plugin di komputer lain.":
        "Write _report.txt and the effect list (.csv) into the output folder, plus the batch summary. The report "
        "explains how to install the fonts and plugins on the other computer.",
    'File laporan sedang dimatikan. Centang "File laporan" di Opsi.':
        'Report files are turned off. Tick "Report files" under Options.',
    "\n\n%d error, lihat tab Log.": "\n\n%d error(s), see the Log tab.",
    "jangan tulis file laporan (_report.txt, daftar efek .csv, ringkasan batch)":
        "don't write report files (_report.txt, effect list .csv, batch summary)",
    # --- 1.6.0 / 1.7.0: turunkan versi project (After Effects 2025 sampai 2019)
    'Hasil: %s': 'Output: %s',
    'Versi project tidak terbaca.': 'The project version could not be read.',
    'Ini bukan file project After Effects (.aep).': 'This is not an After Effects project file (.aep).',
    'Simpan dengan nama lain: file asli tidak boleh ditimpa.':
        'Save under another name: the original file must not be overwritten.',
    'Memeriksa susunan comp dan layer...': 'Checking comps and layers...',
    'PERHATIAN: susunan hasil berbeda dari aslinya:': 'WARNING: the result differs from the original:',
    'File .aep rusak atau tidak lengkap.': 'The .aep file is damaged or incomplete.',
    'Taper di %d stroke shape (fitur AE 2020): diabaikan, garis tampil rata.':
        'Taper on %d shape stroke(s) (AE 2020 feature): ignored, the stroke keeps an even width.',
    'Wave di %d stroke shape (fitur AE 2020): diabaikan.':
        'Wave on %d shape stroke(s) (AE 2020 feature): ignored.',
    'Track matte dari layer yang tidak tepat di atasnya (fitur AE 2023) di %d layer: matte-nya dilepas, layer tampil tanpa matte. %s':
        'Track matte from a layer that is not directly above (AE 2023 feature) on %d layer(s): the matte is removed, the layer shows without it. %s',
    'Layer model 3D (fitur AE 2024), %d layer: jadi shape layer kosong, tidak terlihat. %s':
        '3D model layer (AE 2024 feature), %d layer(s): becomes an empty shape layer, not visible. %s',
    'Layer parametric mesh (fitur AE 2026), %d layer: jadi shape layer kosong, tidak terlihat. %s':
        'Parametric mesh layer (AE 2026 feature), %d layer(s): becomes an empty shape layer, not visible. %s',
    'Environment light (fitur AE 2024), %d layer: jadi ambient light. %s':
        'Environment light (AE 2024 feature), %d layer(s): becomes an ambient light. %s',
    'Renderer Advanced 3D (fitur AE 2024) di %d comp: diganti Classic 3D. %s':
        'Advanced 3D renderer (AE 2024 feature) in %d comp(s): changed to Classic 3D. %s',
    ' (+%d lagi)': ' (+%d more)',
    'Daftar item berbeda (%d -> %d item).': 'The item list differs (%d -> %d items).',
    'Project ini dari After Effects %s, lebih baru dari yang didukung (sampai 2026).':
        'This project is from After Effects %s, newer than supported (up to 2026).',
    'Susunan sama dengan aslinya: %d comp, %d layer.':
        'Same structure as the original: %d comps, %d layers.',
    '%s, layer %d': '%s, layer %d',
    'Comp hilang: %s': 'Comp missing: %s',
    'Project asli tidak bisa dibaca untuk dibandingkan: %s':
        'The original project could not be read for the check: %s',
    'Hasil tidak bisa dibaca: %s': 'The result could not be read: %s',
    'Comp berbeda: %s': 'Comp differs: %s',
    '\n\nTampilkan file-nya?': '\n\nShow the file?',
    'Lihat [ERROR] di bagian RINCIAN.': 'See [ERROR] under DETAILS.',
    '%d fitur diabaikan': '%d feature(s) ignored',
    'susunan berbeda dari aslinya': 'structure differs from the original',
    'dilewati: %s': 'skipped: %s',
    'tulis juga <nama>_AE<tahun>.aep untuk After Effects versi lama (2019-2025)':
        'also write <name>_AE<year>.aep for an older After Effects (2019-2025)',
    'salinan project yang bisa dibuka After Effects versi lama':
        'copy of a project that opens in an older After Effects',
    'versi tujuan: 2025, 2024, 2023, 2022, 2021, 2020 atau 2019 (bawaan 2019)':
        'target version: 2025, 2024, 2023, 2022, 2021, 2020 or 2019 (default 2019)',
    'file hasil (bawaan: <nama>_AE<tahun>.aep di folder yang sama)':
        'output file (default: <name>_AE<year>.aep in the same folder)',
    'TAHUN': 'YEAR',
    'Membuat salinan untuk After Effects %d...': 'Making the copy for After Effects %d...',
    'Salinan AE %d: susunan berbeda dari aslinya (%s)':
        'AE %d copy: structure differs from the original (%s)',
    'Salinan AE %d gagal: %s': 'AE %d copy failed: %s',
    'Versi tujuan tidak dikenal: %s': 'Unknown target version: %s',
    'Project ini (After Effects %s) sudah bisa dibuka di After Effects %d.':
        'This project (After Effects %s) already opens in After Effects %d.',
    'Menurunkan ke After Effects %d...': 'Converting to After Effects %d...',
    'Diabaikan di After Effects %d:': 'Ignored in After Effects %d:',
    'Simpan juga <nama>_AE%d.aep di folder hasil: salinan project yang bisa dibuka After Effects %d (versinya dipilih di samping tombol Turunkan versi). Susunan comp dan layer sama; fitur yang belum ada di versi itu diabaikan.':
        'Also save <name>_AE%d.aep in the output folder: a copy of the project that opens in After Effects %d (choose the version next to the Convert version button). Comps and layers stay the same; features that version does not have are ignored.',
    'Simpan salinan project yang bisa dibuka After Effects versi lama di folder tujuan, tanpa perlu After Effects. Susunan comp dan layer sama; fitur yang belum ada di versi itu diabaikan.':
        'Save a copy of the project that opens in an older After Effects into the destination folder, without After Effects. Comps and layers stay the same; features that version does not have are ignored.',
    'Versi After Effects tujuan untuk Turunkan versi dan opsi Salinan versi lama.':
        'Target After Effects version for Convert version and the older-version copy option.',
    'Salinan untuk After Effects %d tersimpan:\n%s\n\nDari After Effects %s.':
        'Copy for After Effects %d saved:\n%s\n\nFrom After Effects %s.',
    'Turun versi selesai: %s\n\nFolder tujuan: %s':
        'Version conversion done: %s\n\nDestination folder: %s',
    'Turunkan versi': 'Convert version',
    'Turunkan versi project...': 'Convert project to an older version...',
    'Diturunkan ke After Effects %d: %s -> %s': 'Converted to After Effects %d: %s -> %s',
    'Salinan untuk After Effects %d tersimpan: %s': 'Copy for After Effects %d saved: %s',
    'Turun versi selesai: %s': 'Version conversion done: %s',
    'Pilih project yang akan diturunkan ke After Effects %d':
        'Choose the project to convert to After Effects %d',
    'Simpan salinan untuk After Effects %d': 'Save the copy for After Effects %d',
    'Turunkan semua': 'Convert all',
    '%s sudah ada di folder tujuan. Timpa?': '%s already exists in the destination folder. Overwrite it?',
    'Salinan untuk AE %d': 'Copy for AE %d',
    '\nSalinan untuk After Effects %d: %s': '\nCopy for After Effects %d: %s',
    '\nSalinan untuk After Effects %d tidak dibuat: %s': '\nCopy for After Effects %d not made: %s',
    'Diabaikan di After Effects %d: %s': 'Ignored in After Effects %d: %s',
    'Salinan untuk After Effects %d: %s (%d comp, %d layer, susunan sama dengan aslinya).':
        'Copy for After Effects %d: %s (%d comps, %d layers, same structure as the original).',
    'Salinan untuk After Effects %d: %s, susunannya berbeda dari aslinya.':
        'Copy for After Effects %d: %s, its structure differs from the original.',
    'Salinan untuk After Effects %d tidak dibuat: %s': 'Copy for After Effects %d not made: %s',
    '%d PSD disalin untuk AE lama': '%d PSD copied for the older AE',
    '%d PSD tidak ditemukan': '%d PSD not found',
    'PSD dari Photoshop versi baru berisi info compositor yang tidak terbaca After Effects %d. %d file disalin tanpa info itu (layer dan gambarnya sama) ke folder %s, dan project ini memakai salinan tersebut.':
        'PSD files from newer Photoshop versions hold compositor info that After Effects %d cannot read. %d file(s) were copied without it (same layers and pixels) to the folder %s, and this project uses those copies.',
    'PSD tidak ditemukan, jadi tidak bisa disalin untuk After Effects %d (%d): %s. PSD yang disimpan Photoshop versi baru tidak bisa dibuka After Effects %d.':
        'PSD files not found, so they could not be copied for After Effects %d (%d): %s. PSD files saved by a newer Photoshop cannot be opened in After Effects %d.',
    'PSD tidak bisa diperiksa (%d): %s': 'PSD could not be checked (%d): %s',
    'Menyalin PSD untuk After Effects %d (%d/%d): %s': 'Copying PSD for After Effects %d (%d/%d): %s',
}
