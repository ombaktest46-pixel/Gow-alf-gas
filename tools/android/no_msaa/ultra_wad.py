# Appended to the isolated test payload's alf_fx.py. Never edit installed WADs.
# The two verified smoke DDS records are byte-identical in weapon variants 0 and 5.
SPECS['R_W_EXPLOSIVE5.WAD'] = ('GOW3_ALF_COMBAT_FX', {
    '3454958b13f4ba3553ff958dca89a03901ca030c556645c95bf82d451c909761':
    '79a4d6cf028d749360bef12c4342cbe9f2688096da3f0164f6281ee52bff0f9c'
}, SPECS['R_W_EXPLOSIVE0.WAD'][2])
_base_layers = extend_layers
ULTRA = {'CRN050.WAD': ('WORLD',
                {'03f47260baafa82a1a1db2f2f51ca37aef80fdfa6df42d289ae902f4e61d9d80': 'cc9435ebe839ab9b780fbcfd1301991f5956169af70f9fdd5f83a87478fa55aa'},
                ['TXECA2B4C9.19E3864E.dds',
                 'TXE87CC3AE.091CE0D0.dds',
                 'TX8974FDAE.4EF0B1DA.dds',
                 'TX7A0E4A2D.CF54636E.dds',
                 'TX1710BEE2.0540E381.dds',
                 'TXC0209331.FB92274C.dds']),
 'GAZ100.WAD': ('WORLD',
                {'80ad823fd04bc45fe013bcd046fe136cb8c86abf3965587fb0bdf2f12da50678': '5c76d06d48c572b5feccda38586d3e2f33477f77aaa29b8a94891aa48f3f7532'},
                ['TXFAC52125.D4E8B371.dds',
                 'TXDEF8C82E.9F8F6838.dds',
                 'TXD62E177C.0CBAA4E4.dds',
                 'TX82E1D5AE.6B5A300D.dds',
                 'TXC8CB8A96.49998467.dds',
                 'TX9D7AF9E3.EA414142.dds',
                 'TX64561DA5.EF2B4CEB.dds',
                 'TX5E9BE7BD.CF4F6486.dds']),
 'OLY100.WAD': ('WORLD',
                {'599a4186a838aa78e581ad191dce4fad827c281a7f56996ed09212c7f4d7f60d': '1e17c5408895c7a86bcd64d06371e28c6dba578d1ca0d2b0af891698bdffa9e1',
                 '9d09834e32178eccc4ceaf45727aaa2705f3e06bb196377e6567f940e7bbdd53': '8cdaa692f9e164f546cc994d4cd0ed996866bbdeb3c7d119c504b72118659420'},
                ['TXED050A9A.6391CC4B.dds',
                 'TXDEF8C82E.9F8F6838.dds',
                 'TX82FE1AE7.FCB99DD7.dds',
                 'TX4A8160F8.AC579874.dds',
                 'TX0BC2D254.497C3D1A.dds',
                 'TXCF351935.44C63B6C.dds',
                 'TXC8CB8A96.49998467.dds',
                 'TXC02A4A5F.D592FA0A.dds',
                 'TXBDBD5F8A.5080870D.dds',
                 'TX64561DA5.EF2B4CEB.dds',
                 'TX5E9BE7BD.CF4F6486.dds']),
 'OLYTITAN1.WAD': ('TITAN',
                   {'cbad6c29c93fc86656021fb710e1a9a185a3269ddbc2d04357fe3772f2e8eaaf': '1ff348feb1799fccd0f438f281209885d147a9bd4bfb82b48cbb4d7162eec79d'},
                   ['TXF90A2F22.DF685580.dds',
                    'TXA82CA3BE.6969B9BD.dds',
                    'TX916A8B7B.9B8599DA.dds',
                    'TX63A19B61.BA8A6E68.dds',
                    'TX519EB276.D2241D76.dds']),
 'R_POSEIDON00.WAD': ('BOSS',
                      {'eaea94605519f329846f586f1a82951f801d20f0d617e57dc84d77b68fefa336': '68e7d340ef74be1530c316b1d87db6554089936fff598fb231e06819217945f6'},
                      ['TXCE03C521.2E1834C7.dds',
                       'TXC3E36968.EF5650F5.dds',
                       'TXC05B026D.85CE77FF.dds',
                       'TXC02FB935.A8F371F0.dds',
                       'TXB6857B50.6E0146FF.dds',
                       'TX5407C274.16DFD404.dds',
                       'TX2A5D014D.225989E1.dds']),
 'R_POSMAIN00.WAD': ('BOSS',
                     {'1f1ae6957aaee7406b87b912bda232970b611c167c5f3972f57baa72cd9b0709': '4fe925ae57fa1257f4a1de442fa7d155587ff52bdeab8d35d4d8da75e02fb862'},
                     ['TX4CC11E1C.45D9B667.dds',
                      'TX02942235.B6900F21.dds',
                      'TXD15B943C.302D323A.dds',
                      'TX767F03A7.7D962B19.dds',
                      'TX5D63928B.9F375064.dds',
                      'TX45B31743.F5D04965.dds',
                      'TX3BE77B2C.4CA3480C.dds',
                      'TX06575AB9.6EC7A89F.dds']),
 'TITANFIGHT.WAD': ('TITAN',
                    {'7e4611182009d49d11601b8bf613999dae4ca42113a713ae1ddee1573c35f2e9': 'f22743cc80d9699ca44dc210d240bbfe0cef9c7f7db97e9bdebb685b83b763b2'},
                    ['TX9ACE0393.589638EE.dds'])}

ABSOLUTE = {
  "CRN050.WAD": [
    "WORLD",
    {
      "03f47260baafa82a1a1db2f2f51ca37aef80fdfa6df42d289ae902f4e61d9d80": "7a746d5ac48b54352405a6bacce25e6978ad00d8207c02d3d9b1bd0b2a8be493"
    },
    [
      "TXECA2B4C9.19E3864E.dds",
      "TXE87CC3AE.091CE0D0.dds",
      "TX8974FDAE.4EF0B1DA.dds",
      "TX7A0E4A2D.CF54636E.dds",
      "TX1710BEE2.0540E381.dds",
      "TXC0209331.FB92274C.dds"
    ]
  ],
  "GAZ100.WAD": [
    "WORLD",
    {
      "80ad823fd04bc45fe013bcd046fe136cb8c86abf3965587fb0bdf2f12da50678": "5cb05d45cd8f8cc0a660377146b276d34fa370d11288d47b4b0470fa3f43d9aa"
    },
    [
      "TXFAC52125.D4E8B371.dds",
      "TXDEF8C82E.9F8F6838.dds",
      "TXD62E177C.0CBAA4E4.dds",
      "TX82E1D5AE.6B5A300D.dds",
      "TXC8CB8A96.49998467.dds",
      "TX9D7AF9E3.EA414142.dds",
      "TX64561DA5.EF2B4CEB.dds",
      "TX5E9BE7BD.CF4F6486.dds"
    ]
  ],
  "OLY100.WAD": [
    "WORLD",
    {
      "599a4186a838aa78e581ad191dce4fad827c281a7f56996ed09212c7f4d7f60d": "35e47d41f3f37c1a1c7df07f14abcfcfd8bb2bfd4d519ea0a0244d0906a672ea",
      "9d09834e32178eccc4ceaf45727aaa2705f3e06bb196377e6567f940e7bbdd53": "0b07c62db70a53c99d5f20f27749dbecf373677567ff1687cd0d9ce00f2b918e"
    },
    [
      "TXED050A9A.6391CC4B.dds",
      "TXDEF8C82E.9F8F6838.dds",
      "TX82FE1AE7.FCB99DD7.dds",
      "TX4A8160F8.AC579874.dds",
      "TX0BC2D254.497C3D1A.dds",
      "TXCF351935.44C63B6C.dds",
      "TXC8CB8A96.49998467.dds",
      "TXC02A4A5F.D592FA0A.dds",
      "TXBDBD5F8A.5080870D.dds",
      "TX64561DA5.EF2B4CEB.dds",
      "TX5E9BE7BD.CF4F6486.dds"
    ]
  ],
  "OLYTITAN1.WAD": [
    "TITAN",
    {
      "cbad6c29c93fc86656021fb710e1a9a185a3269ddbc2d04357fe3772f2e8eaaf": "66f62a4371802bf11ec0a54d350a22b1bdd90f874ab1472b46cfdce9553b34f6"
    },
    [
      "TXF90A2F22.DF685580.dds",
      "TXA82CA3BE.6969B9BD.dds",
      "TX916A8B7B.9B8599DA.dds",
      "TX63A19B61.BA8A6E68.dds",
      "TX519EB276.D2241D76.dds"
    ]
  ],
  "R_POSEIDON00.WAD": [
    "BOSS",
    {
      "eaea94605519f329846f586f1a82951f801d20f0d617e57dc84d77b68fefa336": "983d8bb61629a26fd5254267c1bc7b513f2438f84b8eb9a75c11cf703241505f"
    },
    [
      "TXCE03C521.2E1834C7.dds",
      "TXC3E36968.EF5650F5.dds",
      "TXC05B026D.85CE77FF.dds",
      "TXC02FB935.A8F371F0.dds",
      "TXB6857B50.6E0146FF.dds",
      "TX5407C274.16DFD404.dds",
      "TX2A5D014D.225989E1.dds"
    ]
  ],
  "R_POSMAIN00.WAD": [
    "BOSS",
    {
      "1f1ae6957aaee7406b87b912bda232970b611c167c5f3972f57baa72cd9b0709": "d1645343729875f3253c2b54791754e12d318de2dfc1daa9d17ca1c3576e7e6e"
    },
    [
      "TX4CC11E1C.45D9B667.dds",
      "TX02942235.B6900F21.dds",
      "TXD15B943C.302D323A.dds",
      "TX767F03A7.7D962B19.dds",
      "TX5D63928B.9F375064.dds",
      "TX45B31743.F5D04965.dds",
      "TX3BE77B2C.4CA3480C.dds",
      "TX06575AB9.6EC7A89F.dds"
    ]
  ],
  "TITANFIGHT.WAD": [
    "TITAN",
    {
      "7e4611182009d49d11601b8bf613999dae4ca42113a713ae1ddee1573c35f2e9": "8dda33e54d65fa2edf20dd6e58b7d820ef8688f2589a0f423cbb3e85abd24e65"
    },
    [
      "TX9ACE0393.589638EE.dds"
    ]
  ],
  "R_CERBERUS00.WAD": [
    "ENEMY",
    {
      "040db540d92ad20a8b56ffb898f365ea768f663d69b33ac8ac933a164a556749": "1f5de904a2d262fa6583c59d8b47b5c82b0fb65c41b7df887722241e649dbde2"
    },
    [
      "TX9E182643.C614316E.dds",
      "TX8DFC492B.D7A890A6.dds",
      "TX4A104642.F3349159.dds",
      "TX4395E116.C8DD1FEE.dds"
    ]
  ],
  "R_CYCLOPS00.WAD": [
    "ENEMY",
    {
      "5b13486dacc0e6e35d376066ec3d58c0f3fef1291e787d73c1f5ebefc847aca6": "abb34c8409efa4bff43b97e60c871c6e2f2e53b54d50b483328fdc74a0fddf7f"
    },
    [
      "TXEAD6B1E6.7FA9DCBE.dds",
      "TX95DA4421.CBE72846.dds"
    ]
  ],
  "R_HADESBIG.WAD": [
    "BOSS",
    {
      "917a9cb1f6be39cb4fde8f44f1680b90332178b1a7733a836e4377093780d257": "aad1a238ef051776c3338896fe7b81895edad7d974bb11f37125b8f2316d526d"
    },
    [
      "TX98BC54A1.08E85C07.dds",
      "TX7FD35866.6EB41B1C.dds",
      "TX79CF55C7.B4835DEE.dds",
      "TX5C4DC332.CEFBD2EA.dds",
      "TX3D5E6DB8.416B999D.dds",
      "TX0585E10F.CB69A9E3.dds",
      "TX02942235.B6900F21.dds",
      "TXEEF37A02.BA43CB73.dds",
      "TXEAD6B1E6.7FA9DCBE.dds",
      "TX9B5239A6.4D59A287.dds",
      "TX957EB72E.369E422A.dds",
      "TX896E9423.DDF1BC69.dds",
      "TX42C9CCD9.52707DDB.dds",
      "TX34095AA4.F8F40719.dds",
      "TX23A9AD3B.709CA452.dds"
    ]
  ],
  "R_HARPY00.WAD": [
    "ENEMY",
    {
      "8ce3ec133d2336233c7a5d8fbcde0ea90ff53d5b8eab48f78e8fb74c58b1f443": "173a2d8758fc4770acc559b60dea5edff3b240da7c7583470eeae2096ad9397e"
    },
    [
      "TXF3634E13.9D83F6C0.dds",
      "TXD5A39078.399D6206.dds",
      "TXA7974E1A.748CA3AC.dds",
      "TX1CD2E001.708BB230.dds",
      "TX1BF24F1E.A731AD6D.dds",
      "TX18C9DB16.26F7D3AB.dds"
    ]
  ],
  "R_HERO00.WAD": [
    "HERO",
    {
      "fdd60c8bd92cbfffdc303428da52d1b857f6b9ff890bb16dee9edbd116dbb842": "e6f1d56a5bafcad33961120058df00eed982c208622389d19e7d8e333548df6b"
    },
    [
      "TX8E95CCF5.19F8E55A.dds",
      "TX4A104642.F3349159.dds",
      "TX4395E116.C8DD1FEE.dds",
      "TX3DEC657A.5633D663.dds",
      "TXE90D274D.FDB1BC40.dds"
    ]
  ],
  "R_MINOTAUR00.WAD": [
    "ENEMY",
    {
      "214365c6e594a7c87c915c5e5dd3de0da0abc6b0f9f374cdb87653f7e4caef70": "9abc387e073d14de1800aa83f55307fae1c8903c357de9b06164503e8a8d6e96"
    },
    [
      "TXB98CA9F0.98D4E6AD.dds",
      "TX9F0E7D5A.93352B19.dds",
      "TX96A2F6C5.ECB5ADEB.dds",
      "TX6D4E5A59.596FC871.dds",
      "TX56226088.80BA9799.dds",
      "TX51D3D5CA.7B75356C.dds",
      "TX39143E0F.F29837FF.dds",
      "TX307C0A53.92F2DF21.dds",
      "TX0176109A.3826ED60.dds"
    ]
  ],
  "R_POSHORSE00.WAD": [
    "BOSS",
    {
      "b331e3af9bae44d96f66a218cdd13f0a19b436abb0e94eebbcebf20540737759": "32e768a1122cee5011a25a9fb6355e4c4197845bddd43aa8cce59a5e4a9eb414"
    },
    [
      "TXD670F69B.62BAF068.dds",
      "TX98BC54A1.08E85C07.dds",
      "TX63CD9ABC.27A75ECE.dds",
      "TX3D5E6DB8.416B999D.dds",
      "TX0C2AC215.AE22C883.dds",
      "TX0585E10F.CB69A9E3.dds",
      "TXB67BBA0A.595BD936.dds",
      "TX8E5A44D8.2257F4A4.dds",
      "TX896E9423.DDF1BC69.dds",
      "TX767F03A7.7D962B19.dds",
      "TX5D63928B.9F375064.dds",
      "TX23A9AD3B.709CA452.dds"
    ]
  ],
  "R_ZEUS00.WAD": [
    "BOSS",
    {
      "b9bbf45d0763c79def1e7655be7ef39cc519ef8461d29cb2f02ff4187dce2d35": "a398df06649e87a8e380b48640a69e14057a6d786cd04199de10d264c1f916af"
    },
    [
      "TXAAAA3083.9CEF7008.dds",
      "TXF90A2F22.DF685580.dds",
      "TXA82CA3BE.6969B9BD.dds",
      "TXA0A1CB5B.13B90A5A.dds",
      "TX9F6DC52F.44129CFB.dds",
      "TX916A8B7B.9B8599DA.dds",
      "TX70B62A78.7C6B4C8B.dds",
      "TX63A19B61.BA8A6E68.dds",
      "TX519EB276.D2241D76.dds",
      "TX51911822.C652EF07.dds",
      "TX2FD307DE.17831D92.dds",
      "TX25CE4EC9.273DCEEF.dds"
    ]
  ],
  "POS050.WAD": [
    "WORLD",
    {
      "fe40ccce94b02f21714f472765d91930b86651110c0180e7807828f0a9a20d27": "9aa8c87363ab42b5b4bc7e4119e272e465a7f1b07b87da310709e4bd00603ff5"
    },
    [
      "TXFD733E4F.C41B0DBB.dds",
      "TXF9192D4B.96352C62.dds",
      "TXE7E1664B.2E0BBEF7.dds",
      "TXE657A982.8035531B.dds",
      "TXE51C6AA3.CA876655.dds",
      "TXE4FFD1EE.6488A4F3.dds",
      "TXE001B7E4.D589C0A8.dds",
      "TXDC8CD0D8.C9CD7001.dds",
      "TXD761ECED.74EBB482.dds",
      "TXC429C9F6.0A82FABC.dds",
      "TXB240CFE7.947EC8E6.dds",
      "TXAEDB903A.6B557578.dds",
      "TXA320FB05.7A54C87F.dds",
      "TXA2FF2B4F.32BB2E40.dds",
      "TX9B4F9C0E.A2445E83.dds",
      "TX9ACE0393.589638EE.dds",
      "TX98BC54A1.08E85C07.dds",
      "TX95FFC61E.7B2AA13A.dds",
      "TX7BB63A97.F7FBE14A.dds",
      "TX789ED060.DA6F3FDD.dds",
      "TX767C72CD.634A20A4.dds",
      "TX722EE894.D5C6B675.dds",
      "TX716AE48C.3E86863B.dds",
      "TX6AFD4FD9.81567256.dds",
      "TX5FB4CAD5.8B00AC69.dds",
      "TX5C4DC332.CEFBD2EA.dds",
      "TX599B8848.D95DE6FD.dds",
      "TX5440B6C3.B8BFDEB0.dds",
      "TX51E7E0AE.6CAFED5F.dds",
      "TX51289689.5F2E112C.dds",
      "TX4F340259.F6E125E5.dds",
      "TX4D3D3DBB.F675DDED.dds",
      "TX48D89478.6AD2F6D6.dds",
      "TX440A6867.4A2AB6A2.dds",
      "TX3D5E6DB8.416B999D.dds",
      "TX39B53136.C515607A.dds",
      "TX36005529.D29DACD2.dds",
      "TX3420A002.C6573E9D.dds",
      "TX27A418FB.48D1B06E.dds",
      "TX26C80D3E.ED8305BD.dds",
      "TX201E42D0.7355506C.dds",
      "TX11C8CB61.75C4B7A5.dds",
      "TX0C9C67A5.72DDCB2A.dds",
      "TX0C5DD9DD.8892CD24.dds",
      "TX06638BF5.27618DBC.dds",
      "TX0585E10F.CB69A9E3.dds",
      "TX02942235.B6900F21.dds",
      "TXFF635EDA.A3253DF3.dds",
      "TXFD01E4C0.614E6A71.dds",
      "TXF4568751.D8030676.dds",
      "TXEC0F04EA.3ADD1284.dds",
      "TXEAD6B1E6.7FA9DCBE.dds",
      "TXE0A3D9BC.C1FA3958.dds",
      "TXD8C83914.4E3556ED.dds",
      "TXD51D34E2.C3CDE96D.dds",
      "TXCD4F9336.121E2D2F.dds",
      "TXC49015AB.70B58585.dds",
      "TXB5006F43.8F1F744D.dds",
      "TXB4B99136.4B8933E1.dds",
      "TXB1EE7938.DE8B3676.dds",
      "TXAE9BB5E8.64A86078.dds",
      "TXA41A5647.7B5FB536.dds",
      "TX9C18D753.DD4E5F65.dds",
      "TX99AF82FE.29CF415F.dds",
      "TX8DFC492B.D7A890A6.dds",
      "TX896E9423.DDF1BC69.dds",
      "TX7E161B64.62E91634.dds",
      "TX7AD3BBED.2A51DE79.dds",
      "TX78D2AEC7.18132A67.dds",
      "TX758EE228.CCB03410.dds",
      "TX74E81D64.D8CFA65B.dds",
      "TX74B02B31.0BD94F3B.dds",
      "TX6C0A9BE2.49A87C9E.dds",
      "TX64919140.874D4121.dds",
      "TX634BAA36.2C8AEAE3.dds",
      "TX55A8525A.AEC18704.dds",
      "TX54DDA09C.25286BE5.dds",
      "TX52B6A701.D3955B1C.dds",
      "TX4B052129.0838A170.dds",
      "TX4650A394.723D5D3E.dds",
      "TX3C38DDD7.AA5AD492.dds",
      "TX3A1A31EA.50C8C931.dds",
      "TX38CBB5B8.D6A94E89.dds",
      "TX23A9AD3B.709CA452.dds",
      "TX22509E0A.72ADA3B4.dds",
      "TX1C70C8A1.0B7B739D.dds",
      "TX18A2EB52.DF3DA774.dds",
      "TX13B6CB90.1EDB7A36.dds",
      "TX0E025C99.9A6F3A77.dds",
      "TX0C33BC11.6D554CE1.dds",
      "TX06F321DE.4DC4BE08.dds",
      "TX02B367F1.DC429161.dds"
    ]
  ],
  "POSSKYBOX_050.WAD": [
    "WORLD",
    {
      "a754d7520452b6e6376f88f9be951b7486afad01445c932b3544d5c9f052da36": "5c33e3ce3b1231d58b822f43c731820c3e44064e3f0e95be0c6fe4354edda152"
    },
    [
      "TX9843855F.75827352.dds",
      "TX7F627DF2.909BD3B3.dds",
      "TX5E617D98.8F59E01A.dds",
      "TX4A7ADB9C.677A95FC.dds"
    ]
  ],
  "R_GRUNT03.WAD": [
    "ENEMY",
    {
      "ffc4aa70068ba0ff43039628803bc388ad300b0af0640db5753f9a29f20b9ddb": "861b90fed0b3a953239e15ca7a7f202670dda8dd5155553d035dd27a426afa28"
    },
    [
      "TXFCD2091D.EE51C633.dds",
      "TX7CA53CDC.9FCEDC6E.dds",
      "TX7661EA5F.1EA643E1.dds"
    ]
  ]
}

def trim_material(data, name, shift=4):
    if shift not in (4,5):
        raise ValueError('Unsupported mip count')
    # LE texture record, DDS header and BC1 levels in descending size.
    if (len(data) < 204 or data[:4] != b'\x07\x00\x01\x00'
            or data[4:60].split(b'\0',1)[0] != name.encode('ascii')
            or data[76:84] != b'DDS |\0\0\0' or data[160:164] != b'DXT1'
            or struct.unpack_from('<I', data, 188)[0]):
        raise ValueError('Expected a named BC1 2D texture')
    h,w,linear,depth,count = struct.unpack_from('<5I', data, 88)
    if w != h or w not in (1024,2048) or linear or depth or count != w.bit_length()-1:
        raise ValueError('Unexpected DDS geometry')
    sizes = [((max(1,w >> i)+3)//4)**2*8 for i in range(count)]
    if len(data) != 204 + sum(sizes):
        raise ValueError('Invalid BC1 mip chain')
    header = bytearray(data[:204])
    struct.pack_into('<II',header,88,h>>shift,w>>shift)
    struct.pack_into('<I',header,104,count-shift)
    return bytes(header) + data[204+sum(sizes[:shift]):]

def repack_materials(source, dest, names, shift=4):
    todo = set(names)
    sizes = {}
    with open(source,'rb') as src, open(dest,'wb') as out:
        for header,kind,name,size,payload in records(src):
            if kind==0xd0001 and name in names:
                if name not in todo:
                    raise ValueError('Duplicate texture')
                todo.remove(name)
                payload = trim_material(payload[:size],name,shift)
                side = struct.unpack_from('<I',payload,88)[0]
                sizes[side] = sizes.get(side,0)+1
                header = header[:4]+struct.pack('<I',len(payload))+header[8:]
                payload += bytes(-len(payload)%16)
            out.write(header)
            out.write(payload)
    if todo:
        raise ValueError('Missing material')
    return sizes

def extend_layers(game,out,layers,*,child,mod_files,game_path):
    result = _base_layers(game,out,layers,child=child,mod_files=mod_files,game_path=game_path)
    absolute = os.getenv('ALF5_ABSOLUTE') == '1'
    catalog = ABSOLUTE if absolute else ULTRA
    targets = {k:v for k,v in catalog.items() if os.getenv('ALF4_'+v[0])=='1'}
    if not targets:
        return result
    flat = not child(game,'dvdroot_ps4').is_dir()
    prefix = Path('EXEC/WAD/PS4_LE') if flat else Path('dvdroot_ps4/EXEC/WAD/PS4_LE')
    overrides = {}
    for _,layer in result:
        for rel,path in mod_files(layer,game):
            overrides[game_path(rel,flat).as_posix().casefold()] = path
    result = list(result)
    for name,(group,hashes,names) in targets.items():
        rel = prefix/name
        try:
            source = overrides.get(rel.as_posix().casefold())
            if source is None:
                source = game
                for part in rel.parts:
                    source = child(source,part)
            key = digest(source)
            if key not in hashes:
                raise ValueError('Unrecognized WAD digest')
            expected = hashes[key]
            shift = 5 if absolute and group!='HERO' else 4
            root = Path(out)/'alf-material-v1'/expected
            dest = root/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.is_file() or digest(dest)!=expected:
                with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                    temp=Path(tmp.name)
                try:
                    sizes = repack_materials(source,temp,names,shift)
                    if digest(temp)!=expected:
                        raise ValueError('Output SHA256 mismatch')
                    os.replace(temp,dest)
                    for side,count in sizes.items():
                        print(f'ALF5_DDS wad={name} format=BC1 width={side} height={side} count={count}',file=sys.stderr)
                finally:
                    temp.unlink(missing_ok=True)
            result.append(('ALF4_'+group+'_'+name,root))
            print(f'ALF_EXP4_WAD verified={name} group={group} size={dest.stat().st_size} trim={shift} textures={len(names)} saved={source.stat().st_size-dest.stat().st_size}',file=sys.stderr)
        except (OSError, ValueError, struct.error) as error:
            print(f'ALF_EXP4_WAD skipped={name} reason={error}',file=sys.stderr)
    return result
