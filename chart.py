"""Render a static, dependency-free chart for the repository landing page."""


def coverage_chart(summary):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 355" width="900" height="355">',
             '<title>Estimated technical declines covered by three member reviews</title>',
             '<rect width="900" height="355" rx="15" fill="#102e41"/>',
             '<g font-family="Arial, sans-serif" fill="white">']
    def label(x, y, text, size=17, color='white', weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{text}</text>')

    label(32, 35, 'UPI    /    AUGUST 2025                                      NPCI   •   TOP 50 MEMBERS PER SIDE', 15, '#8ce5d2', 700)
    label(32, 76, 'Share of estimated technical declines covered by three reviews', 25, weight=700)
    colors = ['#78e3c6', '#9ebbf3']
    for i, item in enumerate(sorted(summary, key=lambda row: row['role'], reverse=True)):
        y = 119 + i * 97
        label(32, y + 16, item['role'], 20, weight=700)
        for j, key in enumerate(['top3_by_count', 'top3_by_rate']):
            width = 450 * item[key] / 60
            row_y = y + 34 * j
            label(194, row_y + 15, ['By count','By rate'][j],17,colors[j])
            parts.append(f'<rect x="292" y="{row_y}" width="{width:.2f}" height="20" rx="3" fill="{colors[j]}"/>')
            label(304 + width, row_y + 16, f'{item[key]:.1f}%', 18, weight=700)
    label(32, 323, 'Each bar uses the total for its own side. A payment can appear on both sides.', 16, '#c4dbe3')
    return '\n'.join(parts + ['</g></svg>',''])
