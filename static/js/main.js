// searchform = document.getElementById('searchform')
// pagelinks = document.getElementsByClassName('page-link')
// keyword = document.getElementsByName('keyword')

// if(searchform){
//     for(let i=0; i<pagelinks.length; i++){
//         pagelinks[i].addEventListener('click', function(e){
//             e.preventDefault()
//             let page = this.dataset.page

//             searchform.innerHTML += `<input value=${page} name="page" hidden/>`
           
//             let attributeWasRemoved = false
//             if(keyword.value==''){
//                 keyword.removeAttribute('name')
//                 attributeWasRemoved = true
//             }
//             searchform.submit()

//              if (attributeWasRemoved) {
//                 keyword.setAttribute('name','keyword')
//              }

//         })
//     }
// }






// const searchform = document.getElementById('searchform');
// const pagelinks = document.getElementsByClassName('page-link');
// const keywordInput = document.querySelector('[name="keyword"]');

// if (searchform) {
//     let pageInput = searchform.querySelector('input[name="page"]');
//     if(!pageInput){
//         pageInput = document.createElement('input')
//         pageInput.type = 'hidden'
//         searchform.appendChild(pageInput)
//     }
//     for (let i = 0; i < pagelinks.length; i++) {
//         pagelinks[i].addEventListener('click', function (e) {
//             e.preventDefault();

//             const page = this.dataset.page;
//             if (page) {
//                 pageInput.name = 'page'
//                 pageInput.value = page
//             }

//             let attributeWasRemoved = false;
//             if (keywordInput && keywordInput.value === '') {
//                 keywordInput.removeAttribute('name')
//                 attributeWasRemoved = true
//             }

//             searchform.submit();

//             if (attributeWasRemoved && keywordInput) {
//                 keywordInput.setAttribute('name', 'keyword');
//             }

//             pageInput.removeAttribute('name')
//         });
//     }
// }


