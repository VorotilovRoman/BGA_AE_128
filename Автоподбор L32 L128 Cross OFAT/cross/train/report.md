# Эксперимент AE/VAE

Статус completed. Протокол fixed_train_val_research. Выборки {'train': 404, 'val': 0, 'test': 0}. Фиксированные исследовательские рецепты; TEST не оценивался.

| Модель | Split | Проверено | TP | FP | FN | Precision | Recall | F1 | Dice | IoU | FP / снимок |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BGA_ConvGN_DAE_128_L128/best.pt [L128] | train | 404/404 | 963 | 449 | 516 | 0.6820 | 0.6511 | 0.6662 | 0.7781 | 0.6368 | 1.1114 |
| BGA_ConvGN_DAE_128_L32/best.pt [L32] | train | 404/404 | 940 | 478 | 539 | 0.6629 | 0.6356 | 0.6489 | 0.7801 | 0.6395 | 1.1832 |
| BGA_ConvGN_DAE_128_L32/best.pt [L32] | train | 404/404 | 724 | 199 | 755 | 0.7844 | 0.4895 | 0.6028 | 0.7470 | 0.5962 | 0.4926 |
| BGA_ConvGN_DAE_128_L128/best.pt [L128] | train | 404/404 | 715 | 189 | 764 | 0.7909 | 0.4834 | 0.6001 | 0.7388 | 0.5858 | 0.4678 |

Параметры и числовые результаты: request.json, records.sqlite3, summary.json, model_comparison.csv.