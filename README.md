# তাফসীর রিপোজিটরি (COMPLETE)

`C:\Users\USER\Downloads\COMPLETE`-এ থাকা সকল তাফসীর কিতাবের আরবি টেক্সট ও মূল ফরম্যাট একত্রে রাখা হয়েছে এই রিপোজিটরিতে। প্রতিটি কিতাবের মূল ফাইল **অপরিবর্তিত** রাখা হয়েছে; কোনো টেক্সট রূপান্তর বা পুনর্লিখন করা হয়নি।

## পরিসংখ্যান

| বিষয় | সংখ্যা |
|------|--------|
| কিতাব/সংকলন ফোল্ডার | ৮২ |
| JSON ফাইল | ৯,৫৮৫ (১.৯ GB) |
| অতিরিক্ত মূল ফাইল (EPUB/CHM/RAR/ZIP) | ৫ (৫৩.৬ MB) |
| পূর্ণ ১১৪ সূরা কভারেজ | ৫২টি কিতাব |

সম্পূর্ণ তালিকা: [CATALOG.md](CATALOG.md) · যন্ত্র-পাঠযোগ্য তালিকা: [MANIFEST.csv](MANIFEST.csv)

## ফোল্ডার বিন্যাস

```
Tafsir_Repository/
├─ books/
│  ├─ 01_tabari/
│  │  ├─ 001.json ... 114.json
│  │  └─ _source/ar_Tafseer_AlTabari.chm
│  ├─ 100_altabarsi/
│  │  └─ 100_altabarsi.json          # একক ফাইলে সমগ্র কিতাব
│  ├─ 42_ibn-abi-hatim/
│  │  ├─ 1.json ... 114.json          # সূরা-ভিত্তিক
│  │  └─ 1/ ... 114/                  # আয়াত-ভিত্তিক ফাইল
│  ├─ basit/
│  │  ├─ basit.json
│  │  └─ _source/{basit.epub,basit.zip}
│  ├─ rida/
│  │  ├─ rida.json
│  │  └─ _source/rida.rar
│  └─ Quran_Dictionary/
│     ├─ al-muyassar-fi-al-gharib/001.json ...
│     ├─ quranhub-ar.maani/001.json ...
│     ├─ tahlil-kalimat-al-qur-an/001.json ...
│     └─ quran-morphology/
├─ _projects/                          # মূল বাকারা/ফাতিহা প্রজেক্টের ZIP
├─ tools/build_catalog.py              # যাচাই ও ক্যাটালগ নির্মাণ
├─ MANIFEST.csv
└─ CATALOG.md
```

প্রতিটি কিতাবের ফোল্ডার নামের সংখ্যাটি মূল আপলোড ব্যাচের ক্রম (`01`–`103`)। `_source/` ফোল্ডারে সেই কিতাবের EPUB/CHM/RAR/ZIP সংস্করণ আছে, যদি থাকে।

## JSON স্কিমা

এই সংগ্রহে পাঁচ ধরনের স্কিমা পাওয়া যায়:

1. **সূরা-ভিত্তিক (per-surah)** — অধিকাংশ কিতাব:
   ```json
   {"tafsir":"Tafsir al-Tabari","author":"...","language":"ar",
    "surah":1,"ayahs":{"1":"...","2":"..."}}
   ```
2. **ফ্ল্যাট তালিকা (flat-list)** — একক ফাইলে সমগ্র কিতাব (`100`–`103`, `62`, `76`–`80`):
   ```json
   [{"surah_name":"...","revelation_type":"Medinan","ayah":"...",
     "tafsir_book":"...","tafsir_content":"..."}]
   ```
3. **book + entries** — `basit`, `rida`:
   ```json
   {"book":{"name":"...","author":"..."},"entries":[{"surah":1,"text":"..."}]}
   ```
4. **পৃষ্ঠা-ভিত্তিক (OpenITI)** — `73_altahawi-ahkam`, `89_alraghib-mufradat`:
   ```json
   {"book":"...","source":"OpenITI: ...","pages":[{"page":"V01P059","text":"..."}]}
   ```
5. **আয়াত-ভিত্তিক ফোল্ডার** — `42_ibn-abi-hatim`-এ সূরা-ফাইলের পাশাপাশি প্রতি আয়াতের আলাদা JSON।

## কভারেজ ও সীমাবদ্ধতা

- ৩০টি ফোল্ডারের সূরা-কভারেজ পূর্ণ ১১৪ নয়। সংখ্যাযুক্ত সূরা-ফাইলের ক্ষেত্রে কোন সূরা অনুপস্থিত তা `CATALOG.md`-এর Notes কলামে দেওয়া আছে।
- ফ্ল্যাট-তালিকা কিতাবগুলোর (যেমন `100_altabarsi`) ফাইলে সাধারণত সূরা ফাতিহা অনুপস্থিত; তাই কভারেজ ১১৩/১১৪।
- `rida` (তাফসীর আল-মানার) উৎস ফাইলে কেবল সূরা ১–১২ আছে।
- `33_ibn-uthaymeen`-এ ৩২টি, `58_shaarawi`-তে ৬১টি সূরা আছে।
- `Quran_Dictionary` আসলে চারটি অভিধান/মরফোলজি সংকলন।
- `73_altahawi-ahkam` ও `89_alraghib-mufradat` পৃষ্ঠা-ভিত্তিক, তাই সূরা-কভারেজ `n/a`।

## যাচাই ও পুনর্নির্মাণ

সব JSON ফাইল Python-এর `json` দিয়ে সম্পূর্ণ পার্স করা হয়েছে; কোনো পার্স ত্রুটি নেই। ক্যাটালগ পুনরায় তৈরি করতে:

```powershell
python tools\build_catalog.py
```

## উৎস

- `Tafsir_Upload_Batches/Batch_1` … `Batch_6`: ৮০টি কিতাব-জিপ
- `New folder`: `basit`, `rida`, ইবন-আদিলের EPUB, তাবারী CHM
- `_projects/`: মূল `BAQARAH_*` ও `FATIHA_*` প্রজেক্ট ZIP (কিতাবের উৎস নয়, তবে COMPLETE-এর অংশ)

## নোট

- ক্লাসিক তাফসীরগুলোর মূল টেক্সট பொது/ঐতিহাসিক হলেও এই ডিজিটাল সংস্করণগুলোর স্ক্র্যাপিং-লাইসেন্স ও ব্যবহার-শর্ত নিজ দায়িত্বে যাচাই করুন।
- বড় ফাইল থাকায় Git রিপোজিটরির আকার প্রায় ২ GB; GitHub-এ পুশ করতে চাইলে Git LFS বিবেচনা করুন।
