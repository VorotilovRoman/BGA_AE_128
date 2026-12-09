# Эксперимент AE/VAE

Статус completed. Протокол fixed_train_val_research. Выборки {'train': 0, 'val': 115, 'test': 0}. Фиксированные исследовательские рецепты; TEST не оценивался.

| Модель | Split | Проверено | TP | FP | FN | Precision | Recall | F1 | Dice | IoU | FP / снимок |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BGA_ConvGN_DAE_128_L128/best.pt [L128] | val | 115/115 | 287 | 109 | 143 | 0.7247 | 0.6674 | 0.6949 | 0.7931 | 0.6572 | 0.9478 |

Параметры и числовые результаты: request.json, records.sqlite3, summary.json, model_comparison.csv.