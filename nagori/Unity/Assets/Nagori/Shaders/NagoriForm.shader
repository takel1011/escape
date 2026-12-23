Shader "Nagori/Form"
{
    Properties { _Kind ("種類 (0景色 .25海 .5人影 1少年)", Float) = 0  _Show ("濃さ", Range(0, 1)) = 1 }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        Cull Off ZWrite On ZTest LEqual
        Pass // 0: 絵のもと
        {
            Name "FORM" Tags { "LightMode" = "NagoriForm" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex FormVert
            #pragma fragment FormFrag
            #pragma multi_compile_local _ NAGORI_SKIN NAGORI_SWAY NAGORI_GHOST NAGORI_WATER
            #include "UnityCG.cginc"
            #include "NagoriForm.hlsl"
            ENDHLSL
        }
        Pass // 1: 太陽から見た奥行き
        {
            Name "SUN" Tags { "LightMode" = "NagoriSun" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex SunVert
            #pragma fragment SunFrag
            #pragma multi_compile_local _ NAGORI_SKIN NAGORI_SWAY NAGORI_GHOST NAGORI_WATER
            #include "UnityCG.cginc"
            #include "NagoriForm.hlsl"
            ENDHLSL
        }
        Pass // 2: 編集画面用
        {
            Name "PEEK" Tags { "LightMode" = "Always" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex PeekVert
            #pragma fragment PeekFrag
            #pragma multi_compile_local _ NAGORI_SKIN NAGORI_SWAY NAGORI_GHOST NAGORI_WATER
            #include "UnityCG.cginc"
            #include "NagoriForm.hlsl"
            ENDHLSL
        }
    }
}
