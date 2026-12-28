/*--------------------------------------------------------------------------*/
/* Global Variables                                                         */
/*--------------------------------------------------------------------------*/

var strUrl = document.URL;
const strBasePath = window.location.hostname === 'xenqos.github.io' ? '/pages' : '';

/*--------------------------------------------------------------------------*/
/* Reload Page                                                              */
/*--------------------------------------------------------------------------*/

function fncReloadPage()
{
  window.location.reload();
}

/*--------------------------------------------------------------------------*/
/* Hide Topbar                                                              */
/*--------------------------------------------------------------------------*/

let numPrevScrollPos = window.pageYOffset;
const numScrollThreshold = 10;

window.onscroll = () =>
{
  let numCurrentScrollPos = window.pageYOffset;
  let numScrollDifference = Math.abs(numCurrentScrollPos - numPrevScrollPos);
  let objTopbarElement = document.getElementById('idTopbar');

  if (numScrollDifference > numScrollThreshold)
  {
    if (numPrevScrollPos > numCurrentScrollPos)
    {
      objTopbarElement.style.top = '0';
    }
    else
    {
      objTopbarElement.style.top = '-6.000rem';
    }

    numPrevScrollPos = numCurrentScrollPos;
  }
};

/*--------------------------------------------------------------------------*/
/* Set & Get Scroll Position                                                */
/*--------------------------------------------------------------------------*/

window.onbeforeunload = () =>
{
  localStorage.setItem(strUrl + '===SP', window.pageYOffset);
};

/*--------------------------------------------------------------------------*/
/* Collapse & Expand                                                        */
/*--------------------------------------------------------------------------*/

function fncShowHide(strIdDiv)
{
  var objElement = document.getElementById(strIdDiv);
  objElement.style.display = (objElement.style.display === 'block') ? 'none' : 'block';
}

function fncShowHideWithMemory(strIdDiv)
{
  var objElement = document.getElementById(strIdDiv);
  var strDisplayState = (objElement.style.display === 'block') ? 'none' : 'block';

  objElement.style.display = strDisplayState;
  localStorage.setItem(strUrl + '===' + strIdDiv, strDisplayState);
}

/*--------------------------------------------------------------------------*/
/* Get ScrollPosition from Local Storage                                    */
/*--------------------------------------------------------------------------*/

function fncGetScrollPosition()
{
  var strScrollPosition = localStorage.getItem(strUrl + '===SP');
  if (strScrollPosition)
  {
    window.scrollTo(0, strScrollPosition);
  }
}

/*--------------------------------------------------------------------------*/
/* Get Div State from Local Storage                                         */
/*--------------------------------------------------------------------------*/

function fncGetDivState()
{
  var arrMatches = document.querySelectorAll('div[id^="idDiv"]');
  var numCounter;
  var strIdDiv;
  var objElement;
  var strDisplayState;

  for (numCounter = 0; numCounter < arrMatches.length; numCounter++)
  {
    strIdDiv = arrMatches[numCounter].getAttribute('id');
    objElement = document.getElementById(strIdDiv);
    strDisplayState = localStorage.getItem(strUrl + '===' + strIdDiv);

    if (strDisplayState === null)
    {
      strDisplayState = 'none';
    }
    objElement.style.display = strDisplayState;
  }
}

/*--------------------------------------------------------------------------*/
/* Audio                                                                    */
/*--------------------------------------------------------------------------*/

var numTimeLastTap = 0;
var numTimeRewind = 10;

/*--------------------------------------------------------------------------*/

function fncPlayLink(strLink)
{
  var objAudio = new Audio(strLink);
  objAudio.play().catch(function(objError) { });
}

/*--------------------------------------------------------------------------*/

function fncRewindTrack(strTrack, event)
{
  if (event)
  {
    event.preventDefault();
  }

  var numTimeNow = new Date().getTime();

  if (numTimeNow - numTimeLastTap < 250)
  {
    return;
  }

  numTimeLastTap = numTimeNow;

  var objTrack = document.getElementById(strTrack);
  var numTimeTarget = Math.max(0, objTrack.currentTime - numTimeRewind);

  objTrack.currentTime = numTimeTarget;
  objTrack.play().catch(function(objError) { });
}

/*--------------------------------------------------------------------------*/

function fncPlayTrack(strTrack, event)
{
  if (event)
  {
    event.preventDefault();
  }

  var numTimeNow = new Date().getTime();

  if (numTimeNow - numTimeLastTap < 250)
  {
    return;
  }

  numTimeLastTap = numTimeNow;

  var objTrack = document.getElementById(strTrack);

  if (objTrack.paused)
  {
    if (objTrack.currentTime < 0.1)
    {
      if (objTrack.currentTime === 0)
      {
        objTrack.play().catch(function(objError) { });
      }
      else
      {
        objTrack.currentTime = 0;
        objTrack.onseeked = function()
        {
          objTrack.play().catch(function(objError) { });
          objTrack.onseeked = null;
        };
      }
    }
    else
    {
      objTrack.play().catch(function(objError) { });
    }
  }
  else
  {
    objTrack.pause();
  }
}

/*--------------------------------------------------------------------------*/
/* Images                                                                   */
/*--------------------------------------------------------------------------*/

function getFullScreen(objElement)
{
  if (objElement.requestFullscreen)
  {
    objElement.requestFullscreen();
  }
}

/*--------------------------------------------------------------------------*/

var strHanziSoundsDir = strBasePath + '/data/zi-sounds/';
var strSoundType = 'opus';

var objAudio = new Audio();

function fncPlayHanzi(strHanziSound)
{
  var strSound = strHanziSoundsDir + strHanziSound + '.' + strSoundType;

  objAudio.src = strSound;
  objAudio.play().catch(function (err)
  {
    console.error('Cannot play:', strSound, err);
  });
}

document.addEventListener('click', function (e)
{
  var objLink = e.target.closest('a[data-hanzi-sound]');
  if (!objLink) return;
  e.preventDefault();
  fncPlayHanzi(objLink.dataset.hanziSound);
});

/*--------------------------------------------------------------------------*/
/* Hanzi SVG                                                                */
/*--------------------------------------------------------------------------*/

function fncGetHanzi()
{
  return new URLSearchParams(window.location.search).get('hanzi');
}

/*--------------------------------------------------------------------------*/

function fncOnLoad(objParameter)
{
  const strText = (objParameter.value !== undefined) ? objParameter.value : objParameter.textContent;
  const strHanzi = strText.trim();
  if (!strHanzi) return;

//  const strBasePath = window.location.hostname === 'xenqos.github.io' ? '/pages' : '';
  window.location.href = strBasePath + '/zones/linguistics/zh-hanzi/pages/hanzi.html?hanzi=' + encodeURIComponent(strHanzi);
}

/*--------------------------------------------------------------------------*/

function fncSetText(strId, strValue)
{
  if (strValue === undefined || strValue === null) return;

  const objElement = document.getElementById(strId);
  if (objElement) objElement.textContent = strValue;
}

/*--------------------------------------------------------------------------*/

function fncSetLink(strId, strUrl, strLabel)
{
  if (!strUrl) return;

  const objElement = document.getElementById(strId);
  if (!objElement) return;

  const objLink = document.createElement('a');
  objLink.href        = strUrl;
  objLink.textContent = strLabel || strUrl;
  objLink.target      = '_blank';
  objLink.rel         = 'noopener';

  objElement.textContent = '';
  objElement.appendChild(objLink);
}

/*--------------------------------------------------------------------------*/

function fncGetColors()
{
  const blnDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

  return {
    stroke:  blnDark ? '#dbdbdb' : '#000000',
    radical: blnDark ? '#dbdbdb' : '#000000',
    outline: blnDark ? '#333333' : '#eeeeee'
  };
}

/*--------------------------------------------------------------------------*/

async function fncLoadHanziData(strHanzi)
{
//  const objResponse = await fetch('../../zh-resources/files/' + encodeURIComponent(strHanzi) + '.json.gz');
  const objResponse = await fetch(strBasePath + '/data/zi-attributes/' + encodeURIComponent(strHanzi) + '.json.gz');
  if (!objResponse.ok) throw new Error('HTTP ' + objResponse.status);

  const objStream = objResponse.body.pipeThrough(new DecompressionStream('gzip'));
  return new Response(objStream).json();
}

/*--------------------------------------------------------------------------*/
/*--------------------------------------------------------------------------*/
/*--------------------------------------------------------------------------*/

//  Medians

/*
function fncDrawMedians(arrMedians)
{
  const objSvg = document.getElementById('idGridTarget');
  if (!objSvg || !Array.isArray(arrMedians)) return;

  const objOld = document.getElementById('idMedians');
  if (objOld) objOld.remove();

  const strNS = 'http://www.w3.org/2000/svg';
  const objGroup = document.createElementNS(strNS, 'g');
  objGroup.setAttribute('id', 'idMedians');
  objGroup.setAttribute('transform', HanziWriter.getScalingTransform(280, 280, 0).transform);

  arrMedians.forEach(function (arrPoints)
  {
    const objLine = document.createElementNS(strNS, 'polyline');
    objLine.setAttribute('class', 'clMedian');
    objLine.setAttribute('points', arrPoints.map(function (arrPoint)
    {
      return arrPoint[0] + ',' + arrPoint[1];
    }).join(' '));
    objGroup.appendChild(objLine);
  });

  objSvg.appendChild(objGroup);
}
*/

/*--------------------------------------------------------------------------*/
/*--------------------------------------------------------------------------*/
/*--------------------------------------------------------------------------*/

async function fncProcessHanzi()
{
  const strHanzi = fncGetHanzi();
  if (!strHanzi) return;

  const objElement = document.getElementById('idHanzi');
  if (!objElement) return;

  const objColors = fncGetColors();

  fncSetLink('idZiDict', 'https://bkrs.info/slovo.php?ch=' + encodeURIComponent(strHanzi), '◎');

  const objDataPromise = fncLoadHanziData(strHanzi);

  var objStrokes = HanziWriter.create('idGridTarget', strHanzi,
  {
    width:                280,
    height:               280,
    padding:              0,

    highlightOnComplete:  false,
    delayBetweenStrokes:  500,
    delayBetweenLoops:    1000,

    strokeColor:          objColors.stroke,
    radicalColor:         objColors.radical,
    outlineColor:         objColors.outline,

    //    strokeColor:          '#000000',
    //    radicalColor:         '#000000',
    //    outlineColor:         '#eeeeee',

    charDataLoader: function(char, onComplete, onError) {
      objDataPromise.then(onComplete, onError);
    }

  });

  document.getElementById('idHanziPlay').addEventListener('click', function()
  {
    objStrokes.animateCharacter();
  });

  document.getElementById('idHanziQuiz').addEventListener('click', function()
  {
    objStrokes.quiz();
  });

  try
  {
    const objData = await objDataPromise;

    fncSetText('idDecomposition', objData.decomposition);
    fncSetText('idSpaceDot01', '·');
    fncSetText('idRadical', objData.radical);

    if (objData.zi_type == 'T')
    {
      fncSetText('idZiType', '▸');
    }
    else if  (objData.zi_type == 'S')
    {
      fncSetText('idZiType', '◂');
    }
    else
    {
      document.getElementById('idZiType').style.display = 'none';
    }

    objSpan = document.createElement('span');
    objSpan.className = 'clTone' + objData.tone;
    objZi = document.getElementById('idZi');
    objSpan.textContent = objData.zi;
    objZi.textContent = '';
    objZi.appendChild(objSpan);

    objSpan = document.createElement('span');
    objSpan.className = 'clTone' + objData.tone;
    objZiAlternative = document.getElementById('idZiAlternative');
    objSpan.textContent = objData.zi_alternative;
    objZiAlternative.textContent = '';
    objZiAlternative.appendChild(objSpan);

    if (objData.zi_variant != null && objData.zi_variant !== "")
    {
      fncSetText('idSpaceDot02', '·');
      objSpan = document.createElement('span');
      objSpan.className = 'clTone' + objData.tone;
      objZiVariant = document.getElementById('idZiVariant');
      objSpan.textContent = objData.zi_variant;
      objZiVariant.textContent = '';
      objZiVariant.appendChild(objSpan);
    }
    else
    {
      document.getElementById('idSpaceDot02').style.display = 'none';
    }

    fncSetText('idPinyin', objData.pinyin);

    fncSetText('idTranslation', objData.translation);
    fncSetText('idEtymologyHint', objData.etymology_hint);
    fncSetText('idRank', objData.rank);

    if (objData.etymology_hint != null && objData.etymology_hint !== "")
    {
      fncSetText('idEtymologyHint', objData.etymology_hint);
    }
    else
    {
      document.getElementById('idEtymologyHint').style.display = 'none';
    }

    if (objData.etymology_type != null && objData.etymology_type !== "")
    {
      if (objData.etymology_type == 'фоноидеограмма')
      {
        fncSetText('idEtymologyType', objData.etymology_type + ':');
        fncSetText('idEtymologySemantic', objData.etymology_semantic);
        fncSetText('idEtymologyPhonetic', objData.etymology_phonetic);
      }
      else
      {
        fncSetText('idEtymologyType', objData.etymology_type);
        document.getElementById('idEtymologySemantic').style.display = 'none';
        document.getElementById('idEtymologyPhonetic').style.display = 'none';
      }
    }
    else
    {
      document.getElementById('idEtymology').style.display = 'none';
    }

/*--------------------------------------------------------------------------*/

    const strPinyin = objData.pinyin;
    const objSound  = document.getElementById('idHanziSound');

    if (strPinyin && objSound)
    {
      objSound.addEventListener('click', function()
      {
        fncPlayHanzi(strPinyin);
      });
    }

//  Medians
//    await objStrokes.getCharacterData();   // wait until Hanzi Writer has drawn its own group
//    fncDrawMedians(objData.medians);

  }
  catch (objError)
  {
    console.error('Failed to load hanzi data:', objError);
  }
}

/*--------------------------------------------------------------------------*/

document.addEventListener('DOMContentLoaded', fncProcessHanzi);

/*--------------------------------------------------------------------------*/

