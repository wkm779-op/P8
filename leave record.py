import turtle

# Setup screen
screen = turtle.Screen()
screen.bgcolor("white")
screen.title("Pepsi Logo with Turtle")

pen = turtle.Turtle()
pen.speed(5)

# Function to draw filled circle
def draw_circle(color, radius, x, y):
    pen.penup()
    pen.goto(x, y - radius)
    pen.pendown()
    pen.fillcolor(color)
    pen.begin_fill()
    pen.circle(radius)
    pen.end_fill()

# Draw outer circle (blue border)
draw_circle("blue", 150, 0, 0)

# Draw upper (red) semi-circle
pen.penup()
pen.goto(0, 0)
pen.setheading(0)
pen.fillcolor("red")
pen.begin_fill()
pen.circle(150, 180)  # semi-circle
pen.goto(0, 0)
pen.end_fill()

# Draw white curved stripe (wave in middle)
pen.penup()
pen.goto(-150, 0)
pen.setheading(-45)
pen.fillcolor("white")
pen.begin_fill()
pen.circle(210, 90)
pen.goto(150, 0)
pen.goto(-150, 0)
pen.end_fill()

# Draw outer circle again to cover edges (smooth border)
pen.pensize(5)
pen.penup()
pen.goto(0, -150)
pen.pendown()
pen.pencolor("blue")
pen.circle(150)

pen.hideturtle()
turtle.done()
