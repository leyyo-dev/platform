# Leyyo Platform

_Leyyo brand assets, project colors and icons, and the catalog generator._

Leyyo’nun marka dosyaları, proje ikonları, ana renkleri ve kısa açıklamaları bu depoda tutulur.

- [Proje kataloğu](docs/projects.md)
- [PDF kataloğu](docs/leyyo-proje-katalogu.pdf)
- [Proje renkleri ve açıklamaları (CSV)](catalog/colors.csv)
- [Marka kılavuzu ve orijinal dosyalar](branding/README.md)

## Proje ikonları

Her SVG’de projenin simgesi ve Leyyo’nun `//` işareti beyaz zemin üzerinde yan yana durur. İlk `/` Leyyo mavisi (`#4F46E5`), ikinci `/` ise proje rengidir. Sol simge ve çerçeve de proje rengini kullanır. Ana renkler her proje için benzersizdir. Üretici mavi ve mor tonlarını proje paletinin dışında tutar ve proje rengiyle beyaz arasında en az 4,5:1 kontrast arar.

`catalog/projects.json` proje adı, kısa açıklama, ana renk ve simgenin kaynağıdır. Özgün proje simgelerinin vektör yolları `commands/glyphs.py` dosyasındadır. SVG’ler `icons/` klasöründe depo adıyla kaydedilir.

## Yeni proje ekleme

Python 3.10 veya üzeriyle, depo kökünde şu komutları çalıştırın.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python commands/projects.py add events-mono "Tools for collecting and routing application events."
```

Kısa proje açıklamalarını İngilizce yazın. Komut kullanılmamış bir ana renk seçer, proje adından bir harf simgesi üretir ve SVG, CSV, Markdown ve PDF dosyalarını günceller. Hazır bir simge için `--glyph flow`, belirli bir renk için örneğin `--color '#B54708'` kullanın. Simge seçenekleri `add --help` çıktısında listelenir.

Katalog verisini ya da bir simge çizimini elle düzenledikten sonra çıktıları yeniden üretin.

```sh
.venv/bin/python commands/projects.py build
```

PDF üretimi Türkçe karakterleri destekleyen Arial, DejaVu Sans veya Liberation Sans kullanır. Özel TrueType dosyaları için `LEYYO_PDF_REGULAR_FONT` ve `LEYYO_PDF_BOLD_FONT` ortam değişkenlerini tanımlayabilirsiniz.

## Marka varlıkları

`branding/` Leyyo’nun orijinal işaretlerini, kelime logosunu ve favicon’larını içerir. Bunların üretimi ayrı bir [marka komutuyla](branding/README.md#generating-the-files) yapılır. Bu komut projenin SVG’leriyle birlikte kullanılan orijinal işaret geometrisini de üretir.
