import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set up the figure
fig, ax = plt.subplots(figsize=(16, 8), dpi=300)
fig.patch.set_facecolor('white')
ax.set_xlim(0, 17)
ax.set_ylim(0, 9)
ax.axis('off')

# Title
ax.text(8.5, 8.2, "AIIS Pipeline Architecture", ha="center", va="center", fontsize=18, fontweight='bold')

def draw_box(ax, cx, cy, w, h, text, color='#ffffff', ec='black', ls='-', lw=2.0, fs=11, boxstyle="round,pad=0.1", text_color='black'):
    # x,y is bottom left
    x = cx - w/2
    y = cy - h/2
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle=boxstyle, 
                                  facecolor=color, edgecolor=ec, linewidth=lw, linestyle=ls)
    ax.add_patch(rect)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs, fontweight='bold', color=text_color)

def draw_arrow(ax, x1, y1, x2, y2, text="", text_color="black", ls='-', ha='center', va='bottom', offset_y=0.2, offset_x=0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=2.5, color='black', ls=ls))
    if text:
        ax.text((x1+x2)/2 + offset_x, (y1+y2)/2 + offset_y, text, ha=ha, va=va, fontsize=10, fontweight='bold', color=text_color)

# Define block coordinates
w = 3.2
h = 1.2

c1 = 2.0 + w/2
c2 = 5.8 + w/2
c3 = 9.6 + w/2
c4 = 13.4 + w/2

y_top = 6.5
y_mid = 4.5
y_bot = 2.5

# Draw Boxes
draw_box(ax, c1, y_top, w, h, "User Input\n(Single URL / Bulk CSV)", '#e1d5e7', '#9673a6', boxstyle="round,pad=0.2")
draw_box(ax, c2, y_top, w, h, "Manifest Routing\nModule", '#dae8fc', '#6c8ebf')
draw_box(ax, c3, y_top, w, h, "Controlled Web\nCrawling Engine", '#dae8fc', '#6c8ebf')
draw_box(ax, c4, y_top, w, h, "DOM Parsing\nEngine", '#dae8fc', '#6c8ebf')

draw_box(ax, c4, y_mid, w, h, "Gemini Fallback\nExtraction Module", '#f8cecc', '#b85450')

draw_box(ax, c4, y_bot, w, h, "Data Cleaning &\nNormalization", '#dae8fc', '#6c8ebf')
draw_box(ax, c3, y_bot, w, h, "MySQL Database\nStorage", '#fff2cc', '#d6b656')
draw_box(ax, c2, y_bot, w, h, "Hybrid Intelligence Engine\n(Rule-Based + Random Forest)", '#d5e8d4', '#82b366')
draw_box(ax, c1, y_bot, w, h, "Analytics Dashboard\n& Visualization", '#e1d5e7', '#9673a6', boxstyle="round,pad=0.2")

# Draw Arrows (Top Row)
draw_arrow(ax, c1 + w/2, y_top, c2 - w/2, y_top)
draw_arrow(ax, c2 + w/2, y_top, c3 - w/2, y_top)
draw_arrow(ax, c3 + w/2, y_top, c4 - w/2, y_top)

# Fallback Logic (Right Column)
draw_arrow(ax, c4, y_top - h/2, c4, y_mid + h/2, "If Failed", "red", ha='left', va='center', offset_x=0.1, offset_y=0, ls='--')
draw_arrow(ax, c4, y_mid - h/2, c4, y_bot + h/2)

# Bypass arrow for success (Curved or offset straight)
# We can draw an arrow from the left side of DOM parsing bottom to left side of Data cleaning top
draw_arrow(ax, c4 - 0.8, y_top - h/2, c4 - 0.8, y_bot + h/2, "Success", "green", ha='right', va='center', offset_x=-0.1, offset_y=0)

# Draw Arrows (Bottom Row - Right to Left)
draw_arrow(ax, c4 - w/2, y_bot, c3 + w/2, y_bot)
draw_arrow(ax, c3 - w/2, y_bot, c2 + w/2, y_bot)
draw_arrow(ax, c2 - w/2, y_bot, c1 + w/2, y_bot)

plt.tight_layout()
plt.savefig("AIIS_U_Shape_Architecture.png", bbox_inches='tight', dpi=300)
print("Saved to AIIS_U_Shape_Architecture.png")
