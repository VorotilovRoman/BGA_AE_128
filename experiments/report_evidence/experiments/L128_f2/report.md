# Эксперимент AE/VAE

Статус completed. Протокол fixed_train_val_research. Выборки {'train': 0, 'val': 115, 'test': 0}. Фиксированные исследовательские рецепты; TEST не оценивался.

| Модель | Split | Проверено | TP | FP | FN | Precision | Recall | F1 | Dice | IoU | FP / снимок |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BGA_ConvGN_DAE_128_L128/best.pt [L128] | val | 115/115 | 305 | 171 | 125 | 0.6408 | 0.7093 | 0.6733 | 0.7780 | 0.6367 | 1.4870 |

Параметры и числовые результаты: request.json, records.sqlite3, summary.json, model_comparison.csv.