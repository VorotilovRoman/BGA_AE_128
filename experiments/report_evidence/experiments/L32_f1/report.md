# Эксперимент AE/VAE

Статус completed. Протокол fixed_train_val_research. Выборки {'train': 0, 'val': 115, 'test': 0}. Фиксированные исследовательские рецепты; TEST не оценивался.

| Модель | Split | Проверено | TP | FP | FN | Precision | Recall | F1 | Dice | IoU | FP / снимок |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BGA_ConvGN_DAE_128_L32/best.pt [L32] | val | 115/115 | 278 | 98 | 152 | 0.7394 | 0.6465 | 0.6898 | 0.8000 | 0.6667 | 0.8522 |

Параметры и числовые результаты: request.json, records.sqlite3, summary.json, model_comparison.csv.