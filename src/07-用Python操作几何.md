# 第 7 章 用 Python 创建和操作几何

前面几章已经认识了 FreeCAD 的各类工作台和工具。转到 Python 后，思路并没有改变：许多工作台——例如 Draft 工作台——都复用 Part 工作台提供的工具和几何类型。本章就在 Python 控制台或宏中直接使用 `Part` 模块，创建并操作这些几何。

## 从 `import Part` 开始

在 Python 里使用 Part 几何，第一步相当于在图形界面中切换到 Part 工作台：导入 `Part` 模块。

```python
import Part
```

导入后，在 Python 控制台键入 `Part.`，通过随之弹出的自动补全窗口，就能浏览该模块可用的方法和属性。花一点时间浏览这份列表，你就能看到 `makeBox`、`makeCircle` 这类只需一行命令就能生成几何形状的便捷函数。许多函数还带有可选参数，可精确控制尺寸和位置。比如输入：

```python
Part.makeBox(3,5,7)
```

这条命令创建一个长方体（也可叫矩形棱柱，rectangular prism）：第一个参数 `3` 是沿 X 轴的长度，第二个参数 `5` 是沿 Y 轴的宽度，第三个参数 `7` 是沿 Z 轴的高度。控制台会显示类似 `<Solid object at 0x5f43600>` 的结果，其中的十六进制地址随运行环境而异。重要的是：已经有一个 Part 形状在内存中创建出来了。

## 内存中的形状与文档对象

`Part.makeBox()` 返回的是一个几何形状，它不会自动加入当前 FreeCAD 文档，也不会自动出现在模型树或三维视图里。此刻我们拥有的只是一个原始几何形状，而不是“文档里多了一个盒子”。

> **提示**
>
> 请始终区分两件事：“变量指向的形状”和“文档里的对象”。前者是内存里的几何数据，后者是文档树中的一个节点，拥有属性并能在界面上显示。给变量赋值不会创建文档对象；`addObject()` 创建的文档对象一开始也没有形状，直到你把形状赋给它的 `Shape`。

FreeCAD 的一个基本设计是：文档对象（document object）与它所承载的几何彼此独立。文档对象是容器，它把形状保存在 `Shape` 属性中，还可以拥有其他属性。参数化对象（parametric object）则能在某个属性变化时动态重算自己的几何。例如，修改参数化长方体的长度属性，它会按新长度自动重新生成长方体。相比之下，由 `Part.makeBox()` 手工得到的形状不保存构造参数，也不会因其他属性改变而自动更新；只要不在程序中操作它，它就保持不变。也就是说，它是非参数化的静态结果。

要把形状纳入当前文档，需要让它成为某个文档对象（例如 `Part::Feature`）的 `Shape`。先确认至少有一个文档处于打开状态，然后执行：

> **提示**
>
> 下面的操作要求当前有一个文档，`FreeCAD.ActiveDocument` 才会是可用的文档对象。如果在控制台里它返回 `None`，请先新建或打开一个文档。本章代码既可以在 Python 控制台中逐段运行，也可以保存为宏；若在控制台输入循环等多行语句，要按缩进书写，并如后文所述按两次 Enter 运行。

```python
boxShape = Part.makeBox(3,5,7)
myObj = FreeCAD.ActiveDocument.addObject("Part::Feature","MyNewBox")
myObj.Shape = boxShape
FreeCAD.ActiveDocument.recompute()
```

逐句看这四行：

1. `boxShape = Part.makeBox(3,5,7)` 按长、宽、高分别为 3、5、7 的尺寸创建长方体，存入变量 `boxShape`。它仍然只存在于内存中。
2. `myObj = FreeCAD.ActiveDocument.addObject("Part::Feature", "MyNewBox")` 在当前活动文档中新建类型为 `Part::Feature`、名称为 `MyNewBox` 的文档对象，并交给变量 `myObj`。新对象随即出现在文档树中。`addObject()` 的第一个参数是对象类型，第二个参数是对象名称。
3. `myObj.Shape = boxShape` 把几何形状挂接到 `myObj` 的 `Shape` 属性上。`Shape` 和 `Height` 一样都是属性，区别在于它接受的是 Part 形状，而不是数字。这一步才把几何真正纳入文档。
4. `FreeCAD.ActiveDocument.recompute()` 让文档重新计算并刷新，使新对象及其几何出现在图形界面中。

普通的 `Part::Feature` 是非参数化对象。它提供存放几何的位置和通用属性，但本身不保存“长度 3、宽度 5、高度 7”这样的构造参数，也不会在修改某个尺寸后重新生成形状；它保存的就是赋给它的那个形状。要得到尺寸可调的长方体，应使用 Part 工作台的参数化长方体，或者编写自己的参数化对象——后者正是下一章的主题。

这并不是说 `Part::Feature` 没有用处。它适合承载已经算好的固定形状，也是脚本把内存形状交给界面显示的通用载体；只是它不会替你记住生成过程。

给 `myObj.Shape` 赋值的方式，与修改其他属性（例如 `box.Height = 5`）没有本质区别。许多图形界面操作在脚本中也表现为“设置属性，再让文档重算”这两步。

## Part 形状的拓扑组成

前文介绍三维建模时，已经接触过形状的各个组成部分。在 Python 中，这些拓扑（topology）部件同样可以直接访问。一个 Part 形状总是提供下列属性：

- `Vertexes`：三维空间中的点，定义几何的角点或端点。
- `Edges`：连接两个顶点的直线或曲线。
- `Wires`：由一条或多条首尾相连的边构成的开放或闭合环路。
- `Faces`：由一条或多条线框围成的曲面。
- `Shells`：由彼此相连的面组成的连续表面。
- `Solids`：由一张或多张闭合的壳包围起来的三维体积。

> **提示**
>
> 属性名是 `Vertexes`，不是 `Vertices`；它保存的是顶点对象的列表。判断单个对象的类型则用 `ShapeType`，例如顶点返回 `Vertex`，边返回 `Edge`。写循环和判断时，请以 API 的拼写和返回值为准。

这六个属性都是 Python 列表，可长可短，也可以为空，取决于所查看的形状。以刚才的长方体为例：它有 8 个 `Vertexes`、12 条 `Edges`、6 个 `Faces`、1 个 `Shell` 和 1 个 `Solid`；而一条直线段只有 2 个 `Vertexes` 和 1 个 `Edge`，其余列表为空。可以这样直接打印这些列表：

```python
print(boxShape.Vertexes)
print(boxShape.Edges)
print(boxShape.Wires)
print(boxShape.Faces)
print(boxShape.Shells)
print(boxShape.Solids)
```

列表中的每个元素都是可以继续访问的形状对象。例如，遍历 `Faces`、逐个读取 `Area`，就能得到每个面的面积：

```python
for f in boxShape.Faces:
    print(f.Area)
```

在 Python 控制台中输入这段循环时，循环体要缩进；写完最后一行后再按一次 Enter，留下空行，也就是常说的“按两次 Enter”，代码才会运行。长方体的六个面两两相对且全等，面积分别为 3×5=15、3×7=21 和 5×7=35，所以会得到两个 15、两个 21 和两个 35；输出顺序并不固定。

同样，可以遍历每条边，打印它的起点和终点：

```python
for e in boxShape.Edges:
    print("New edge")
    print("Start point:")
    print(e.Vertexes[0].Point)
    print("End point:")
    print(e.Vertexes[1].Point)
```

`boxShape` 有一个 `Vertexes` 属性，它的每一条 `Edge` 也有自己的 `Vertexes` 属性。长方体的每条直边恰好有两个顶点，而整个长方体共有 8 个顶点；边上的顶点也属于长方体的顶点列表。不过不要把这个观察推广为“一条边永远有两个顶点”：完整圆只需要一个顶点，它的起点和终点重合。对这类闭合边使用 `Vertexes[1]` 就不合适，需要另找表示起止位置的方法。

`ShapeType` 用来判断一个形状属于哪个拓扑层次：

```python
print(boxShape.ShapeType)
print(boxShape.Faces[0].ShapeType)
print(boxShape.Vertexes[2].ShapeType)
```

第一行打印 `boxShape` 顶层形状的类型。它由 `Part.makeBox()` 创建为实体，因此输出 `Solid`。第二行访问 `Faces` 列表中的第一个面（索引 0），它是 `Face`；第三行访问 `Vertexes` 列表中的第三个顶点（索引 2），它是 `Vertex`。列表索引从 0 开始。

## 从顶点一步步构造实体

Part 形状的层级可以概括为：顶点构成边，边连成线框，线框围出面，面拼成壳，闭合的壳围成实体，而各类形状又可以收进复合体。

1. **顶点**（`Vertex`）：最基础的几何元素，是空间中的一个点。
2. **边**（`Edge`）：由底层几何确定的一段直线或曲线。直线段通常由两个顶点确定；完整圆只需要一个顶点。
3. **线框**（`Wire`）：由一条或多条边连接而成，可以是闭合的，也可以是开放的。
4. **面**（`Face`）：由闭合线框围出的曲面。位于主边界内部的附加线框会成为面上的孔洞。
5. **壳**（`Shell`）：由若干彼此相连的面组成的连续表面。
6. **实体**（`Solid`）：当壳完全闭合、没有缺口并围出确定体积时，就可以形成实体。
7. **复合体**（`Compound`）：把任意数量、任意类型的形状——顶点、边、线框、面、壳或实体——收进同一个容器。复合体是多个形状的集合，其中的形状不必彼此接触。

这解释了如何“从零搭出一个零件”：先有顶点，连成边，围成闭合线框，再构成面，拼成闭合的壳，最终得到实体。下面用一个完整例子走一遍这个过程。

### 底层几何与边不是一回事

先看轮廓。要构造的平面形状由上下两条水平直线段和左右两条圆弧围成：上下是直线，左右两侧分别向外鼓出，最终形成一个封闭轮廓。

第一步，创建四个基础点：

```python
V1 = FreeCAD.Vector(0,10,0)
V2 = FreeCAD.Vector(30,10,0)
V3 = FreeCAD.Vector(30,-10,0)
V4 = FreeCAD.Vector(0,-10,0)
```

第二步，用两对点创建两条直线段：

```python
L1 = Part.LineSegment(V1,V2)
L2 = Part.LineSegment(V4,V3)
```

这里没有显式创建 `Vertexes` 对象，而是直接把 `FreeCAD.Vector` 传给 `Part.LineSegment`。原因是此时得到的是底层几何，还不是真正的边。`Part.LineSegment`、`Part.Circle`、`Part.Arc`、`Part.Ellipse` 和 `Part.BSpline` 定义的是曲线本身；它们单独存在时只是几何定义，不会自动成为拓扑中的边。

在 FreeCAD 中，边总是由这类底层几何构造而来，底层几何保存在边的 `Curve` 属性中。边可以看作对底层几何的一层包装：它赋予曲线拓扑身份和起止范围，同时仍引用原来的几何。有了边以后，通过 `Curve` 就能查看它包装的是什么。

第三步，创建圆弧。一条圆弧由三个点确定：起点、终点，以及位于弧上、决定弯曲方向和弯曲程度的中间点。`Part.Arc` 正好接受这三个点：

```python
VC1 = FreeCAD.Vector(-10,0,0)
C1 = Part.Arc(V1,VC1,V4)
VC2 = FreeCAD.Vector(40,0,0)
C2 = Part.Arc(V2,VC2,V3)
```

`C1` 从 `V1` 出发，经过左侧的 `VC1`，在 `V4` 结束；`C2` 从 `V2` 出发，经过右侧的 `VC2`，在 `V3` 结束。它们与两条直线段一起，构成轮廓的四条边。

第四步，把底层几何转成边。现在有两条直线段 `L1`、`L2` 和两条圆弧 `C1`、`C2`，用 `Part.Edge` 将它们包装为边：

```python
E1 = Part.Edge(L1)
E2 = Part.Edge(L2)
E3 = Part.Edge(C1)
E4 = Part.Edge(C2)
```

有了边，就可以查看 `E1` 背后的几何：

```python
print(E1.Curve)
```

它显示构造 `E1` 时使用的直线段几何，而不是边的端点列表。类似地，`E3.Curve` 展示圆弧背后的几何定义。

底层几何还提供等价的 `toShape()` 方法。下面四行可以代替上面的 `Part.Edge` 包装，得到同样的边：

```python
E1 = L1.toShape()
E2 = L2.toShape()
E3 = C1.toShape()
E4 = C2.toShape()
```

两种写法任选其一，得到 `E1` 至 `E4` 后，后续步骤完全相同。

第五步，把四条边连成线框。`Part.Wire` 接收边的列表，所以要注意方括号，更重要的是各边的连接顺序：

```python
W = Part.Wire([E1,E4,E2,E3])
```

列表中的边必须首尾相接。本例按 `E1`、`E4`、`E2`、`E3` 的顺序沿轮廓排列，构成一个闭合环路。构造完成后立即检查：

```python
print(W.isClosed())
```

它返回 `True` 或 `False`。只有闭合的线框才能用来创建面；如果得到 `False`，应回头检查取点、连接顺序以及是否有缺边，而不是急着进入下一步。确认闭合后，把这条线框交给 `Part.Face`：

```python
F = Part.Face(W)
```

这四条边都位于 Z=0 的平面上，且线框闭合，所以得到一个完整的面。若向 `Part.Face` 传入多条线框——一条主边界，几条位于其内部的线框——内部的线框就会成为面上的孔洞。

### 拉伸：面得到实体，线框得到壳

第六步，把面 `F` 沿 +Z 方向拉伸 10 个单位：

```python
P = F.extrude(FreeCAD.Vector(0,0,10))
```

此时 `P` 已经是一个实体。检查它的类型：

```python
print(P.ShapeType)
```

输出为 `Solid`。对一张面进行拉伸，结果总是实体：面沿拉伸方向扫过，形成包含顶面、底面和侧面的封闭体积。

如果改为拉伸线框本身，结果就不同了：

```python
S = W.extrude(FreeCAD.Vector(0,0,10))
print(S.ShapeType)
```

这次输出 `Shell`。轮廓沿 Z 轴扫出的只是开放的壳：它有侧面，却没有封住上下两端的顶面和底面。因此 `S` 是一层缺少上下表面的壳，并不围成实心体积。两段代码的拉伸向量完全相同，区别只在于被拉伸的对象是面还是线框。

回看这两次拉伸：`F` 是面，拉伸后得到实体；`W` 是线框，拉伸后得到的只是壳。输入对象的拓扑层次高一级，`extrude()` 给出的结果也相应高一级。可以顺便打印 `len(P.Faces)` 和 `len(S.Faces)`：前者为 6，包括上下两个端面和四个侧面；后者为 4，只有四个侧面。

### 把结果放进文档并显示

现在有了最终实体 `P`。要把它显示在屏幕上，同样可以创建一个通用文档对象，再把形状赋给它的 `Shape`：

```python
myObj2 = FreeCAD.ActiveDocument.addObject("Part::Feature","My_Strange_Solid")
myObj2.Shape = P
FreeCAD.ActiveDocument.recompute()
```

`Part` 模块还提供了一个更快的显示捷径，用来代替上面的操作：

```python
Part.show(P)
```

`Part.show()` 会在当前文档中创建一个通用的 `Part::Feature` 对象，把形状挂到它的 `Shape` 上，并刷新文档。它还接受一个可选的名称参数，并会返回新创建的对象，例如：

```python
Part.show(P, "MyNamedSolid")
```

如果当前没有活动文档，`Part.show()` 会创建一份。需要完全掌控文档、对象类型和其他属性时，仍可使用上面的 `addObject()` 写法；只想快速显示或临时看一眼形状时，`Part.show()` 更省事。函数签名和说明可以在 Python 控制台里用 `help(Part.show)` 查看。

写自己的脚本时，可以按固定顺序核对中间结果：点是 `Vector`，直线和圆弧是底层几何，包装后的结果是 `Edge`，连成线框后用 `isClosed()` 确认闭合，创建 `Face` 后再拉伸，最后用 `ShapeType` 检查得到的到底是 `Solid` 还是 `Shell`。出错时，往往是某一层的对象类型不对，或者线框没有真正闭合。

## 分清三个层次

走完这个例子，可以把用到的对象分成三层：

- **底层几何**：`Part.LineSegment`、`Part.Arc` 等，描述曲线“是什么”，它们保存在边的 `Curve` 属性中。
- **拓扑形状**：`Part.Edge`、`Part.Wire`、`Part.Face`、`Part.Shell`、`Part.Solid`、`Part.Compound` 等。`boxShape`、`P`、`S` 都属于这一层，是内存中的形状对象，区别在于拓扑层次以及是否闭合。
- **文档对象**：`myObj`、`myObj2`，由 `FreeCAD.ActiveDocument.addObject()` 创建，或由 `Part.show()` 代劳。它们拥有名称、`Shape` 等属性，并接入文档树与界面。

`Part.makeBox()` 这样的函数往往一步跨过好几层，直接给出可用的形状；手工构造则把每一步摊开，让你看清每一层在做什么。以后在脚本里得到一个形状时，不妨先问三个问题：它是底层几何，还是已经包装成边？它的顶层 `ShapeType` 是什么？它只存在于内存，还是已经挂到某个文档对象上？能回答这些问题，就能判断下一步该调用哪些方法，以及形状为什么可能没有显示出来。

本章的形状都是脚本一步步显式重建出来的静态结果。下一章会把这种“手工重建形状”的方法封装成参数化对象：属性改变时重新执行这些构造步骤，让形状自动更新。关于 Part 形状脚本化的更多说明和示例，可以继续阅读上游的 [Part scripting](https://wiki.freecad.org/Topological_data_scripting) 页面。

> **原文依据**：[Manual:Creating and manipulating geometry](https://wiki.freecad.org/Manual:Creating_and_manipulating_geometry)
