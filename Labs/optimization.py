# Multivariate optimization demo for ENGR 21 - Computer Engineering Fundamentals.
# Demonstrates gradient descent and Nelder-Mead.
#
# Copyright 2026, Matt Zucker. All rights reserved.

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backend_bases import MouseButton

######################################################################
# gradient descent optimizer - note that fun is currently unused
# but could be used to determine convergence

def gradient_descent_solver(fun, grad, xy, scl):

    while True:

        dx, dy = grad(xy[0], xy[1])
        xy = xy - scl * np.array([dx, dy])

        yield xy

######################################################################
# nelder mead optimizer - no convergence testing performed, generates
# an infinite sequence of updates
#
# algorithm from https://en.wikipedia.org/wiki/Nelder%E2%80%93Mead_method

def nelder_mead_solver(fun, simplex):

    f_values = fun(simplex[:,0], simplex[:,1])
    
    alpha = 1
    gamma = 2
    rho = 0.5
    sigma = 0.5

    while True:

        # step 1: order

        # if order is [1, 2, 0] then f_values.min() == f_values[1] and f_values.max() == f_values[0]
        order = f_values.argsort()

        f_values = f_values[order]
        simplex = simplex[order]

        yield (simplex, None, 'after step 1')

        # step 2: calculate centroid of all points except last
        xo = simplex[:-1].mean(axis=0)

        # step 3: reflection
        xr = xo + alpha * (xo - simplex[-1])
        fr = fun(xr[0], xr[1])

        yield (simplex, xr, 'here is xr')

        if fr < f_values[-2] and fr >= f_values[0]:

            simplex[-1] = xr
            f_values[-1] = fr

            yield (simplex, None, 'replaced worst with xr')

            continue

        elif fr < f_values[0]:

            # step 4: expansion

            xe = xo + gamma * (xr - xo)
            fe = fun(xe[0], xe[1])

            yield (simplex, xe, 'here is xe')

            if fe < fr:
                
                simplex[-1] = xe
                f_values[-1] = fe

                yield(simplex, None, 'replaced worst with xe')

                continue

            else:

                simplex[-1] = xr
                f_values[-1] = fr

                yield (simplex, None, 'replaced worst with xr')

                continue

        else:

            # step 5: contraction

            if fr < f_values[-1]:

                xc = xo + rho * (xr - xo)
                fc = fun(xc[0], xc[1])

                yield (simplex, xc, 'here is xc on the outside')

                if fc < fr:
                    simplex[-1] = xc
                    f_values[-1] = fc

                    yield (simplex, None, 'replaced worst with xc')
                    continue
            
            else:

                xc = xo + rho * (simplex[-1] - xo)
                fc = fun(xc[0], xc[1])

                yield (simplex, xc, 'here is xc on the inside')

                if fc < f_values[-1]:

                    simplex[-1] = xc
                    f_values[-1] = fc

                    yield (simplex, None, 'replaced worst with xc')
                    continue

            # step 6: contraction

            for i in range(1, len(simplex)):
                simplex[i] = simplex[0] + sigma * (simplex[i] - simplex[0])
                f_values[i] = fun(simplex[i,0], simplex[i,1])

            yield (simplex, None, 'contracted')

######################################################################
# demo function 1 of 4

def bowl(x, y):
    return x**2 + y**2

def bowl_grad(x, y):
    return 2*x, 2*y

######################################################################
# demo function 2 of 4

def long_bowl(x, y):
    return 0.1 * x**2 + y**2

def long_bowl_grad(x, y):
    return 0.2*x, 2*y

######################################################################
# demo function 3 of 4
# function from https://en.wikipedia.org/wiki/Rosenbrock_function
# gradient courtesy of Wolfram Alpha

def rosenbrock(x, y):
    
    a = 1
    b = 100

    return (a - x)**2 + b * (y - x**2)**2

def rosenbrock_grad(x, y):

    a = 1
    b = 100

    dfdx = -2*a + 4*b*x**3 - 4*b*x*y + 2*x
    dfdy = 2*b*(y - x**2)

    return dfdx, dfdy

######################################################################
# demo function 4 of 4
# function from https://en.wikipedia.org/wiki/Himmelblau's_function
# gradient courtesy of Wolfram Alpha

def himmelblau(x, y):

    return (x**2 + y - 11)**2 + (x + y**2 - 7)**2

def himmelblau_grad(x, y):

    dfdx = 2*(2*x*(x**2 + y - 11) + x + y**2 - y)
    dfdy = 2*(x**2 + 2*y*(x + y**2 - 7) + y - 11)

    return dfdx, dfdy

######################################################################
# assemble the functions into a list for plotting

FUNCTIONS = [
    ('bowl', bowl, bowl_grad, 0.1, [-2, 2], [-2, 2]),
    ('long_bowl', long_bowl, long_bowl_grad, 0.1, [-2, 2], [-2, 2]),
    ('rosenbrock', rosenbrock, rosenbrock_grad, 0.0005, [-2, 2], [-1, 3]),
    ('himmelblau', himmelblau, himmelblau_grad, 0.005, [-6, 6], [-6, 6])
]

######################################################################
# helper class used for demo code below

class GradientDescentPlotHelper:

    # initialize gradient descent for a given function
    def __init__(self, fig, ax, fname, fun, grad, grad_scale):

        self.fig = fig
        self.ax = ax
        self.fname = fname
        self.fun = fun
        self.grad = grad
        self.grad_scale = grad_scale
        
        self.dot, = ax.plot(0, 0, 'r.')

        self.arrow, = ax.plot([0, 1], [0, 0], 'r-')

        self.dot.set_visible(False)
        self.arrow.set_visible(False)
        self.reset()

    # called when user clicks to restart gradient descent
    def reset(self):
        self.clicks_remaining = 1

    # called to add method-specific decorations to plot
    def draw(self):

        if self.clicks_remaining:

            self.ax.set_title(f'function: {self.fname}; method: grad.; need a click')
        else:

            xy = self.cur_pos


            dxy = np.array( self.grad(xy[0], xy[1]) )

            self.dot.set_data([xy[0]], [xy[1]])

            self.ax.set_title(f'function: {self.fname}; method: grad.')
            
            x0, y0 = xy
            x1, y1 = xy - self.grad_scale * dxy

            self.arrow.set_data([x0, x1], [y0, y1])
            self.arrow.set_visible(True)

            self.dot.set_visible(True)

        self.fig.canvas.draw()

    # called after each click on plot
    def on_click(self, pos):
        print('clicked at', pos)
        self.cur_pos = pos
        self.clicks_remaining = 0
        return True

    # called to do a single iteration of the method - state comes from generator below
    def on_update(self, state):
        self.cur_pos = state
        self.draw()

    # return a generator (i.e. function that yields states)
    def generator(self):
        return gradient_descent_solver(self.fun, self.grad, self.cur_pos, self.grad_scale*0.1)
    
######################################################################
# helper class used for demo code below

class NelderMeadPlotHelper:

    # initialize nelder mead for a given function
    def __init__(self, fig, ax, fname, fun, *args):

        self.fig = fig
        self.ax = ax
        self.fname = fname
        self.fun = fun

        self.simplex = np.zeros((3, 2))
        self.action = 'initialized'

        self.sline, = plt.plot([0], [0], 'r.-')
        self.tp, = plt.plot([0], [0], 'mo')

        self.reset()

    # called when user clicks to restart nelder mead
    def reset(self):
        self.points_clicked = 0
        self.test_point = None

    # called to add method-specific decorations to plot
    def draw(self):

        if self.points_clicked < 3:

            clicks_remaining = 3 - self.points_clicked

            self.ax.set_title(f'function: {self.fname}; method: nm.; need {clicks_remaining} clicks')

        else:

            self.ax.set_title(f'function: {self.fname}; method: nm.; {self.action}')

        if self.points_clicked == 0:
            self.sline.set_visible(False)
        else:
            self.sline.set_visible(True)
            if self.points_clicked < 3:
                pc = np.arange(self.points_clicked)
            else:
                pc = [0, 1, 2, 0]
            self.sline.set_data(self.simplex[pc, 0], self.simplex[pc, 1])

        if self.test_point is not None:
            self.tp.set_data([self.test_point[0]], [self.test_point[1]])
            self.tp.set_visible(True)
        else:
            self.tp.set_visible(False)

        self.fig.canvas.draw()

    # called after each click on plot
    def on_click(self, pos):

        assert self.points_clicked < 3

        self.simplex[self.points_clicked] = pos
        self.points_clicked += 1

        return self.points_clicked == 3

    # called to do a single iteration of the method - state comes from generator below
    def on_update(self, state):
        
        self.simplex, self.test_point, self.action = state

        self.draw()

    # return a generator (i.e. function that yields states)
    def generator(self):
        return nelder_mead_solver(self.fun, self.simplex)

######################################################################
# list of helpers for demo

PLOT_HELPERS = [
    GradientDescentPlotHelper, 
    NelderMeadPlotHelper
]

######################################################################
# our main demo class

class OptimizationDemo:

    # set up demo
    def __init__(self):

        self.fig, self.ax = plt.subplots()

        self.h_contour = None

        self.plot_helper_index = len(PLOT_HELPERS) - 1

        self.init_function(0)

        self.fig.canvas.mpl_connect('key_press_event', self.on_press)
        self.fig.canvas.mpl_connect('button_press_event', self.on_click)

        print()
        print('press SPACE to update after initializing with clicks')
        print('press Alt + SPACE to fast-forward update')
        print('press M to toggle the method')
        print('press W to toggle the function')
        print()

    # initialize a function to optimize 
    def init_function(self, which):

        self.which_function = which

        self.state = 'INIT'

        self.fname, self.fun, self.grad, self.grad_scale, (x0, x1), (y0, y1) = FUNCTIONS[which]

        xrng = np.linspace(x0, x1, 301)
        yrng = np.linspace(y0, y1, 301)

        x, y = np.meshgrid(xrng, yrng)

        z = self.fun(x, y)

        zmin = z.min()
        zmax = z.max()

        z = (z - zmin) / (zmax - zmin)
        z = 0.999 * z + 0.001

        self.ax.clear()

        self.h_contour = plt.contour(xrng, yrng, np.log(z), 20)
        #self.h_contour = plt.contour(xrng, yrng, z, 100)

        self.ax.set_xlim(x0, x1)
        self.ax.set_ylim(y0, y1)

        self.plot_helper = PLOT_HELPERS[self.plot_helper_index](
            self.fig, self.ax, self.fname, self.fun, self.grad, self.grad_scale
        )

        self.plot_helper_initialized = False

        self.plot_helper.draw()

    # run the demo
    def run(self):

        plt.show()

    # called when key pressed
    def on_press(self, event):

        if event.key == 'w':
            self.init_function((self.which_function + 1) % len(FUNCTIONS))
        elif event.key == ' ':
            if self.plot_helper_initialized:
                state = next(self.generator)
                self.plot_helper.on_update(state)
        elif event.key == 'alt+ ':
            if self.plot_helper_initialized:
                for i in range(20):
                    state = next(self.generator)
                self.plot_helper.on_update(state)
        elif event.key == 'm':
            self.plot_helper_index = (self.plot_helper_index + 1) % len(PLOT_HELPERS)
            self.init_function(self.which_function)

    # called when mouse clicked
    def on_click(self, event):

        if event.button is MouseButton.LEFT:

            coords = np.array([event.xdata, event.ydata])

            if self.plot_helper_initialized:
                self.plot_helper.reset()

            self.plot_helper_initialized = self.plot_helper.on_click(coords)
            self.plot_helper.draw()

            if self.plot_helper_initialized:
                self.generator = self.plot_helper.generator()
                
                
# our main function
def main():

    demo = OptimizationDemo()

    demo.run()


main()
