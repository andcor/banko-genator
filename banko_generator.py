# /// script
# requires-python = ">=3.8"
# dependencies = [
#   "click",
# ]
# ///
import random
import click


def make_column_ranges(minnum, maxnum):
    # One column per decade (10-19, 20-29, ...).
    # First column starts at minnum, last column ends at maxnum,
    # so a round top number (e.g. 90, 150) lives in the top column.
    start_decade = minnum // 10
    end_decade = (maxnum - 1) // 10
    ranges = []
    for d in range(start_decade, end_decade + 1):
        lo = d * 10
        hi = d * 10 + 9
        if d == start_decade:
            lo = minnum
        if d == end_decade:
            hi = maxnum - 1
        ranges.append((lo, hi))
    return ranges

def generate_plate(ranges):
    random.seed()
    columns = len(ranges)
    n_num = int(columns * 1.67)
    n_num = int(n_num/3)*3
    cols = []
    for i in range(columns):
        lo, hi = ranges[i]
        cols.append([random.randrange(lo, hi + 1)])

    for i in range(n_num-columns):
        while True:
            col = random.randrange(columns)
            lo, hi = ranges[col]
            number = random.randrange(lo, hi + 1)
            if (len(cols[col]) < 3) and number not in cols[col]:
                cols[col].append(number)
                break

    return cols

def place_in_rows(columns, cols):
    rows = [[0]*columns, [0]*columns, [0]*columns]
    rowlen = [0,0,0]
    n_num = int(columns * 1.67)
    n_num = int(n_num/3)*3
    n_per_row = int(n_num/3)

    if (n_per_row*3 != n_num):
        if ((n_per_row*3+1) != n_num):
            # +2
            n_per_row = [n_per_row+1, n_per_row+1, n_per_row]
            random.shuffle(n_per_row)
        else:
            n_per_row = [n_per_row+1, n_per_row, n_per_row]
            random.shuffle(n_per_row)
    else:
        n_per_row = [n_per_row, n_per_row, n_per_row]
    twos = []
    ones = []

    for index, col in enumerate(cols):
        if (len(col) == 3):
            scol = sorted(col)
            rows[0][index] = scol[0]
            rows[1][index] = scol[1]
            rows[2][index] = scol[2]
            rowlen[0] += 1
            rowlen[1] += 1
            rowlen[2] += 1
        elif (len(col) == 2):
            twos.append(index)
        else:
            ones.append(index)

    for index in twos:
        scol = sorted(cols[index])
        full = -1
        for i in range(3):
            if rowlen[i] == n_per_row[i]:
                full = i

        if full == -1:
            full = random.randrange(3)

        x = 0
        for i in range(3):
            if i == full:
                continue
            rows[i][index] = scol[x]
            rowlen[i] += 1
            x += 1

    for index in ones:
        scol = sorted(cols[index])
        rownums = list(range(3))
        random.shuffle(rownums)
        for i in rownums:
            if rowlen[i] != n_per_row[i]:
                rows[i][index] = scol[0]
                rowlen[i] += 1
                break

    return rows

def html_start(filename, minnum, maxnum):
    file = open(filename, "w")
    file.write("<html>\r\n")
    file.write("<head>\r\n")
    file.write("<title>Bankoplade %d til %d</title>\r\n" % (minnum, maxnum))
    file.write("<style>")
    file.write("@page { size: A4; margin: 10mm; }")
    file.write("body { width: 180mm; }")
    file.write("table { width: 180mm; border-collapse: collapse; margin-bottom: 8mm; page-break-inside: avoid; }")
    file.write("table, th, td {")
    file.write("  border: 1px solid black;")
    file.write("}")
    file.write("td {")
    file.write("  text-align: center;")
    file.write("  height: 18mm;")
    file.write("  font-size: 18pt;")
    file.write("  padding: 0;")
    file.write("}")
    file.write(".call-plate-page { page-break-before: always; font-family: sans-serif; }")
    file.write(".call-grid { border-collapse: collapse; margin-top: 4mm; }")
    file.write(".call-grid td { border: 1px solid #555; width: 16mm; height: 16mm;")
    file.write("  text-align: center; vertical-align: middle; font-size: 11pt; font-family: sans-serif; }")
    file.write(".call-grid td.empty { border: 1px solid #ddd; background: #f8f8f8; }")
    file.write(".call-tiles { display: flex; flex-wrap: wrap; width: 180mm; margin-top: 6mm; }")
    file.write(".call-tile { width: 15mm; height: 15mm; border: 1px dashed #aaa;")
    file.write("  display: flex; align-items: center; justify-content: center;")
    file.write("  font-size: 10pt; font-family: sans-serif; box-sizing: border-box; margin: 0.5mm; }")
    file.write("</style>")
    file.write("</head>\r\n")
    file.write("<body>\r\n")
    file.close()

def html_split(filename):
    file = open(filename, "a")
    for _ in range(3):
        file.write("</br>")
    file.close()

def html_table(filename, rows):
    file = open(filename, "a")
    file.write("<table>\r\n")
    for i in range(3):
        file.write("<tr>\r\n")
        for j in range(len(rows[i])):
            if rows[i][j] == 0:
                file.write("<td></td>\r\n")
            else:
                file.write("<td>%d</td>\r\n" % rows[i][j])
        file.write("</tr>\r\n")
    file.write("</table>\r\n")
    file.close()

def html_call_plate(filename, minnum, maxnum):
    ranges = make_column_ranges(minnum, maxnum)
    max_col_len = max(hi - lo + 1 for lo, hi in ranges)

    file = open(filename, "a")

    # Page 1: tracking grid — place drawn tiles here to see what's called
    file.write('<div class="call-plate-page">\r\n')
    file.write('<p>Opråbsplade %d&ndash;%d</p>\r\n' % (minnum, maxnum))
    file.write('<table class="call-grid">\r\n')
    for row in range(max_col_len):
        file.write('<tr>\r\n')
        for lo, hi in ranges:
            n = lo + row
            if n <= hi:
                file.write('<td>%d</td>\r\n' % n)
            else:
                file.write('<td class="empty"></td>\r\n')
        file.write('</tr>\r\n')
    file.write('</table>\r\n')
    file.write('</div>\r\n')

    # Page 2: cut-out tiles for the bag, ordered for easy cutting
    file.write('<div class="call-plate-page">\r\n')
    file.write('<p>Klip ud &mdash; l&aelig;g i pose</p>\r\n')
    file.write('<div class="call-tiles">\r\n')
    for lo, hi in ranges:
        for n in range(lo, hi + 1):
            file.write('<div class="call-tile">%d</div>\r\n' % n)
    file.write('</div>\r\n')
    file.write('</div>\r\n')

    file.close()

def html_end(filename):
    file = open(filename, "a")
    file.write("</body>\r\n")
    file.write("</html>\r\n")
    file.close()


@click.command()
@click.option('--filename', default='testfil.htm', show_default=True, help='Output HTML file')
@click.option('--minnum', default=1, show_default=True, help='Lowest number on plates')
@click.option('--maxnum', default=90, show_default=True, help='Highest number on plates')
@click.option('--plates', default=2, show_default=True, help='Number of plates to generate')
@click.option('--call-plate/--no-call-plate', default=False, show_default=True,
              help='Append call-plate tracking grid and cutout tiles (minnum..maxnum-1)')
def main(filename, minnum, maxnum, plates, call_plate):
    ranges = make_column_ranges(minnum, maxnum)
    columns = len(ranges)
    html_start(filename, minnum, maxnum)
    for _ in range(plates):
        cols = generate_plate(ranges)
        rows = place_in_rows(columns, cols)
        html_table(filename, rows)
        html_split(filename)
    if call_plate:
        html_call_plate(filename, minnum, maxnum)
    html_end(filename)
    click.echo("Written %d plates (%d-%d) to %s" % (plates, minnum, maxnum - 1, filename))


if __name__ == '__main__':
    main()
