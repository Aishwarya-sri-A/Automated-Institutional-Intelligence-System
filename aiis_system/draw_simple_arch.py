import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(10, 14), dpi=300)
fig.patch.set_facecolor('white')
ax.set_xlim(0, 10)
ax.set_ylim(0, 12)
ax.axis('off')

# Title
ax.text(5, 11.5, "AIIS Linear System Architecture", ha="center", va="center", fontsize=16, fontweight='bold')

def draw_box(ax, x, y, w, h, text, color='#ffffff', ec='black', ls='-', lw=2.0, fs=11, boxstyle="round,pad=0.1", text_color='black'):
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle=boxstyle, 
                                  facecolor=color, edgecolor=ec, linewidth=lw, linestyle=ls)
    ax.add_patch(rect)
    ax.text(x+w/2, y+h/2, text, ha='center', va='center', fontsize=fs, fontweight='bold', color=text_color)

def draw_arrow(ax, x1, y1, x2, y2, text="", text_color="black", ls='-'):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=2.5, color='black', ls=ls))
    if text:
        ax.text((x1+x2)/2 + 0.1, (y1+y2)/2, text, ha='left', va='center', fontsize=10, fontweight='bold', color=text_color)

# Define block coordinates (center alignment x=3.5, width=3.0, height=0.6)
w = 4.0
h = 0.7
x_c = 5.0 - w/2

# Y positions
y_A = 10.5
y_B = 9.3
y_C = 8.1
y_D = 6.9
y_E = 6.9  # Offset to the right
y_F = 5.3
y_G = 4.1
y_H = 2.9
y_I = 1.7

# Draw Blocks
draw_box(ax, x_c, y_A, w, h, "User Input\n(Single URL / Bulk CSV Upload)", '#e1d5e7', '#9673a6', boxstyle="round,pad=0.2")
draw_box(ax, x_c, y_B, w, h, "Manifest Routing Module", '#dae8fc', '#6c8ebf')
draw_box(ax, x_c, y_C, w, h, "Controlled Web Crawling Engine", '#dae8fc', '#6c8ebf')
draw_box(ax, x_c, y_D, w, h, "DOM Parsing Engine", '#dae8fc', '#6c8ebf')
draw_box(ax, x_c + 3.5, y_E - 0.8, w - 0.5, h, "Gemini Fallback\nExtraction Module", '#f8cecc', '#b85450')
draw_box(ax, x_c, y_F, w, h, "Data Cleaning & Normalization", '#dae8fc', '#6c8ebf')

# Database uses cylinder approximation
draw_box(ax, x_c, y_G, w, h, "MySQL Database Storage", '#fff2cc', '#d6b656')

# Hybrid engine uses diamond approximation by making it slightly wider/taller or just standard
draw_box(ax, x_c - 0.5, y_H, w + 1.0, h, "Hybrid Intelligence Engine\n(Rule-Based + Random Forest)", '#d5e8d4', '#82b366')

draw_box(ax, x_c, y_I, w, h, "Analytics Dashboard & Visualization", '#e1d5e7', '#9673a6', boxstyle="round,pad=0.2")

# Draw Arrows
cx = 5.0  # center x
draw_arrow(ax, cx, y_A, cx, y_B + h)
draw_arrow(ax, cx, y_B, cx, y_C + h)
draw_arrow(ax, cx, y_C, cx, y_D + h)
draw_arrow(ax, cx, y_D, cx, y_F + h, "Success", "green")

# Fallback arrow logic
# From DOM Parsing right side to Gemini top
draw_arrow(ax, x_c + w, y_D + h/2, x_c + 3.5 + (w-0.5)/2, y_E - 0.1, "If Parsing Fails", "red", ls='--')

# From Gemini bottom to Data Cleaning right side
draw_arrow(ax, x_c + 3.5 + (w-0.5)/2, y_E - 0.8, cx, y_F + h)

draw_arrow(ax, cx, y_F, cx, y_G + h)
draw_arrow(ax, cx, y_G, cx, y_H + h)
draw_arrow(ax, cx, y_H, cx, y_I + h)

plt.tight_layout()
plt.savefig("AIIS_Linear_Architecture.png", bbox_inches='tight', dpi=300)
print("Saved to AIIS_Linear_Architecture.png")
