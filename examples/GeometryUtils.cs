using System;

namespace GeometryUtils
{
    /// <summary>
    /// 二维点
    /// </summary>
    public class Point2D
    {
        public double X { get; set; }
        public double Y { get; set; }

        public Point2D(double x, double y)
        {
            X = x;
            Y = y;
        }

        public double DistanceTo(Point2D other)
        {
            double dx = X - other.X;
            double dy = Y - other.Y;
            return Math.Sqrt(dx * dx + dy * dy);
        }

        public override string ToString()
        {
            return $"({X}, {Y})";
        }
    }

    /// <summary>
    /// 几何计算工具类
    /// </summary>
    public static class GeometryHelper
    {
        /// <summary>
        /// 计算两点之间的距离
        /// </summary>
        public static double Distance(Point2D a, Point2D b)
        {
            return a.DistanceTo(b);
        }

        /// <summary>
        /// 计算三角形面积（海伦公式）
        /// </summary>
        public static double TriangleArea(Point2D a, Point2D b, Point2D c)
        {
            double ab = Distance(a, b);
            double bc = Distance(b, c);
            double ca = Distance(c, a);
            double s = (ab + bc + ca) / 2.0;
            return Math.Sqrt(s * (s - ab) * (s - bc) * (s - ca));
        }

        /// <summary>
        /// 判断点是否在圆内
        /// </summary>
        public static bool IsPointInCircle(Point2D point, Point2D center, double radius)
        {
            return Distance(point, center) <= radius;
        }

        /// <summary>
        /// 计算圆的面积
        /// </summary>
        public static double CircleArea(double radius)
        {
            return Math.PI * radius * radius;
        }
    }
}
