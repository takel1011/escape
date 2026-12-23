Shader "Hidden/Nagori/Finish"
{
    Properties { _MainTex ("", 2D) = "white" {} }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        HLSLINCLUDE
        #pragma target 3.5
        #include "UnityCG.cginc"
        #include "NagoriFinish.hlsl"
        FinMid FinVert(float4 pos : POSITION, float2 uv : TEXCOORD0) { FinMid o; o.clip = UnityObjectToClipPos(pos); o.uv = uv; return o; }
        ENDHLSL
        Pass // 0: 線になる場所
        {
            HLSLPROGRAM
            #pragma vertex FinVert
            #pragma fragment EdgeFrag
            ENDHLSL
        }
        Pass // 1: 絵にする
        {
            HLSLPROGRAM
            #pragma vertex FinVert
            #pragma fragment FinishFrag
            ENDHLSL
        }
    }
}
