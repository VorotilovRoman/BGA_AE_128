# Эксперимент AE/VAE

Статус completed. Протокол fixed_train_val_research. Выборки {'train': 0, 'val': 115, 'test': 0}. Фиксированные исследовательские рецепты; TEST не оценивался.

| Модель | Split | Проверено | TP | FP | FN | Precision | Recall | F1 | Dice | IoU | FP / снимок |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BGA_ConvGN_DAE_128_L32/best.pt [L32] | val | 115/115 | 309 | 195 | 121 | 0.6131 | 0.7186 | 0.6617 | 0.7803 | 0.6398 | 1.6957 |

Параметры и числовые результаты: request.json, records.sqlite3, summary.json, model_comparison.csv.